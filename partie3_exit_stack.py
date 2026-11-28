from contextlib import ExitStack


def write_multiple_files(paths: list[str], content: str = "test\n") -> None:
    with ExitStack() as stack:
        files = [stack.enter_context(open(p, "w", encoding="utf-8")) for p in paths]
        for f in files:
            f.write(content)


if __name__ == "__main__":
    write_multiple_files(["a.txt", "b.txt", "c.txt"])