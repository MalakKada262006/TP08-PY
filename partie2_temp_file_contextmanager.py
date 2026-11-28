from contextlib import contextmanager
from pathlib import Path


@contextmanager
def temp_file(filename: str = "temp.txt"):
    path = Path(filename)
    f = path.open("w", encoding="utf-8")
    try:
        yield f
    finally:
        if not f.closed:
            f.close()
        if path.exists():
            path.unlink()


if __name__ == "__main__":
    with temp_file("temp_2.txt") as f:
        f.write("Autre test\n")