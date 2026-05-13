import uvicorn


def main() -> int:
    uvicorn.run("api.app:app", host="0.0.0.0", port=8000, log_level="info")
    return 0


if __name__ == "__main__":
    main()
