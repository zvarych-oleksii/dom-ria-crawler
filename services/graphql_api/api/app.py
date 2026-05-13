from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from starlette_graphene3 import GraphQLApp, make_graphiql_handler

from api.context import build_context
from api.schema import schema
from common.db import build_engine, make_session_factory


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = build_engine()
    app.state.session_factory = make_session_factory(engine)
    yield
    engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    async def context_value(request: Request):
        session = request.app.state.session_factory()
        try:
            yield build_context(request, session)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.mount(
        "/graphql",
        GraphQLApp(
            schema=schema,
            on_get=make_graphiql_handler(),
            context_value=context_value,
        ),
    )

    @app.get("/health")
    def health():
        return {"ok": True}

    return app


app = create_app()
