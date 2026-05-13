import logging
import os
import subprocess
import sys

from common.db import build_engine, make_session_factory
from consumer.rabbit import run_consumer


def run_migrations() -> None:
    subprocess.run(["alembic", "upgrade", "head"], check=True)


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    run_migrations()
    engine = build_engine()
    factory = make_session_factory(engine)
    run_consumer(os.environ["RABBITMQ_URL"], factory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
