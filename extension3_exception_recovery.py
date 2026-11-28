from contextlib import contextmanager


class SuppressAndRecover:
    def __init__(self, *exceptions: type[BaseException]) -> None:
        self.exceptions = exceptions or (Exception,)
        self.last_error: BaseException | None = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        if exc_type is not None and issubclass(exc_type, self.exceptions):
            self.last_error = exc_val
            print(f"Exception interceptée et reprise : {exc_type.__name__}: {exc_val}")
            return True
        return False


@contextmanager
def recover_from(exc_types: tuple[type[BaseException], ...] = (ValueError,)):
    try:
        yield
    except exc_types as exc:
        print(f"Reprise automatique après {type(exc).__name__} : {exc}")


if __name__ == "__main__":
    with SuppressAndRecover(ValueError) as ctx:
        print("Avant erreur")
        raise ValueError("Donnée invalide ignorée")

    print("Reprise normale après le bloc with ; erreur capturée =", ctx.last_error)

    with recover_from((ZeroDivisionError,)):
        _ = 1 / 0

    print("Reprise normale après division par zéro")