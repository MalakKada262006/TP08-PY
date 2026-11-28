from contextlib import contextmanager


class FakeDBConnection:
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        self.closed = False
        self.in_transaction = False

    def begin(self) -> None:
        self.in_transaction = True
        print(f"[{self.dsn}] BEGIN TRANSACTION")

    def execute(self, query: str) -> None:
        if not self.in_transaction:
            self.begin()
        print(f"[{self.dsn}] EXEC: {query}")

    def commit(self) -> None:
        print(f"[{self.dsn}] COMMIT")
        self.in_transaction = False

    def rollback(self) -> None:
        print(f"[{self.dsn}] ROLLBACK")
        self.in_transaction = False

    def close(self) -> None:
        self.closed = True
        print(f"[{self.dsn}] CONNEXION FERMÉE")


@contextmanager
def db_transaction(dsn: str):
    conn = FakeDBConnection(dsn)
    conn.begin()
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()
    finally:
        if not conn.closed:
            conn.close()


if __name__ == "__main__":
    with db_transaction("postgresql://localhost/app") as db:
        db.execute("INSERT INTO users VALUES (1, 'Alice')")

    try:
        with db_transaction("postgresql://localhost/app") as db:
            db.execute("INSERT INTO users VALUES (2, 'Bob')")
            raise RuntimeError("Échec réseau en cours d'écriture")
    except RuntimeError:
        pass