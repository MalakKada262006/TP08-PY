from contextlib import ExitStack
from datetime import datetime
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class ConnectionManager:
    def __init__(self, service_name: str) -> None:
        self.service_name = service_name
        self.connected = False

    def __enter__(self):
        self.connected = True
        print(f"[{datetime.now()}] Connexion à {self.service_name} établie.")
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        self.connected = False
        print(f"[{datetime.now()}] Déconnexion de {self.service_name}.")
        if exc_type:
            print(f"[{datetime.now()}] Erreur détectée : {exc_type.__name__} — {exc_value}")
        return False


def run_nominal() -> None:
    with ExitStack() as stack:
        log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
        conn = stack.enter_context(ConnectionManager("Serveur X"))
        log.write(f"[{datetime.now()}] Tâche effectuée sur {conn.service_name}\n")


def run_error_simulation() -> None:
    try:
        with ExitStack() as stack:
            log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
            conn = stack.enter_context(ConnectionManager("Base Y"))
            log.write(f"[{datetime.now()}] Début du traitement sur {conn.service_name}\n")
            raise RuntimeError("Erreur de traitement")
    except RuntimeError as exc:
        print(f"[{datetime.now()}] Exception capturée hors du bloc with : {exc}")


if __name__ == "__main__":
    run_nominal()
    run_error_simulation()