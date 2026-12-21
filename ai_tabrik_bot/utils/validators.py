from pathlib import Path


def valid_name(value: str) -> bool:
    value = value.strip()
    return 2 <= len(value) <= 100


def valid_wishes(value: str) -> bool:
    return len(value.strip()) <= 300


def safe_extension(path: str, allowed: set[str]) -> bool:
    return Path(path).suffix.lower().lstrip(".") in allowed
