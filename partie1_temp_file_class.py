from pathlib import Path


class TempFileWriter:
    def __init__(self, filename: str = "temp.txt") -> None:
        self.filepath = Path(filename)
        self.f = None

    def __enter__(self):
        self.f = self.filepath.open("w", encoding="utf-8")
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        if self.f is not None and not self.f.closed:
            self.f.close()
        if self.filepath.exists():
            self.filepath.unlink()
        return False


if __name__ == "__main__":
    with TempFileWriter("temp_1.txt") as f:
        f.write("Contenu temporaire\n")