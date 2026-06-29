from pathlib import Path


def create_directory(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)