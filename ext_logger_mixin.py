from contextlib import ExitStack
from datetime import datetime


class TimestampLoggerMixin:
    def format_msg(self, message: str) -> str:
        prefix = getattr(self, "service_name", self.__class__.__name__)
        return f"[{datetime.now().isoformat(timespec='seconds')}] [{prefix}] {message}"

    def log_line(self, log_file, message: str) -> None:
        log_file.write(self.format_msg(message) + "\n")


class LoggedConnectionManager(TimestampLoggerMixin):
    def __init__(self, service_name: str, log_file) -> None:
        self.service_name = service_name
        self.log_file = log_file

    def __enter__(self):
        self.log_line(self.log_file, "Connexion établie.")
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        if exc_type:
            self.log_line(self.log_file, f"Erreur : {exc_type.__name__} — {exc_value}")
        self.log_line(self.log_file, "Déconnexion propre.")
        return False


if __name__ == "__main__":
    with ExitStack() as stack:
        log_file = stack.enter_context(open("log_mixin.txt", "a", encoding="utf-8"))
        conn = stack.enter_context(LoggedConnectionManager("API Paiement", log_file))
        conn.log_line(log_file, "Transaction validée.")