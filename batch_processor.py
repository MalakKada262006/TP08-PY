from contextlib import ExitStack
import csv
from datetime import datetime
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class LogWriter:
    """Gestionnaire de contexte dédié à l'écriture horodatée dans le fichier journal."""

    def __init__(self, log_path: str | Path) -> None:
        self.log_path = Path(log_path)
        self._file = None

    def __enter__(self) -> "LogWriter":
        try:
            self._file = self.log_path.open("a", encoding="utf-8")
        except OSError as exc:
            raise RuntimeError(f"Impossible d'ouvrir le journal '{self.log_path}' : {exc}") from exc
        return self

    def write(self, level: str, message: str) -> None:
        if self._file is None or self._file.closed:
            raise RuntimeError("Le fichier journal est fermé ou non initialisé.")
        timestamp = datetime.now().isoformat(timespec="seconds")
        line = f"[{timestamp}] [{level}] {message}\n"
        try:
            self._file.write(line)
            self._file.flush()
        except OSError as exc:
            raise RuntimeError(f"Erreur d'écriture dans '{self.log_path}' : {exc}") from exc

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        if exc_type is not None and self._file is not None and not self._file.closed:
            try:
                timestamp = datetime.now().isoformat(timespec="seconds")
                self._file.write(
                    f"[{timestamp}] [ERROR] Interruption du lot : {exc_type.__name__} — {exc_value}\n"
                )
            except OSError:
                pass
        if self._file is not None and not self._file.closed:
            try:
                self._file.close()
            except OSError:
                pass
        return False


class BatchProcessor:
    """Gestionnaire de contexte orchestrant la lecture d'un CSV et la journalisation."""

    def __init__(self, csv_path: str | Path, log_path: str | Path = "journal.log") -> None:
        self.csv_path = Path(csv_path)
        self.log_path = Path(log_path)
        self._stack: ExitStack | None = None
        self.logger: LogWriter | None = None
        self._csv_file = None
        self.reader: csv.DictReader | None = None

    def __enter__(self) -> "BatchProcessor":
        stack = ExitStack()
        try:
            self.logger = stack.enter_context(LogWriter(self.log_path))
            self.logger.write("INFO", f"Début du traitement du lot '{self.csv_path}'.")

            try:
                self._csv_file = stack.enter_context(
                    self.csv_path.open("r", encoding="utf-8", newline="")
                )
            except OSError as exc:
                self.logger.write("ERROR", f"Échec d'ouverture du CSV '{self.csv_path}' : {exc}")
                raise RuntimeError(f"Impossible d'ouvrir le fichier CSV '{self.csv_path}' : {exc}") from exc

            self.reader = csv.DictReader(self._csv_file)
            if not self.reader.fieldnames:
                msg = f"Le fichier CSV '{self.csv_path}' est vide ou sans en-têtes."
                self.logger.write("ERROR", msg)
                raise ValueError(msg)

            self._stack = stack
            return self
        except BaseException:
            stack.close()
            raise

    def process_rows(self) -> None:
        if self.reader is None or self.logger is None:
            raise RuntimeError("BatchProcessor doit être utilisé dans un bloc 'with'.")

        try:
            for index, row in enumerate(self.reader, start=1):
                operation = (row.get("operation") or "").strip()
                target = (row.get("target") or "").strip()

                if not operation or not target:
                    raise ValueError(f"Ligne {index} invalide : 'operation' et 'target' sont requis ({row}).")

                self.logger.write("INFO", f"Ligne {index} — Début : {operation} sur {target}")
                # Traitement simulé
                result = self._simulate_operation(operation, target)
                print(f"[OK] Ligne {index} : {result}")
                self.logger.write("INFO", f"Ligne {index} — Fin : {result}")
        except csv.Error as exc:
            self.logger.write("ERROR", f"Erreur de format/lecture CSV : {exc}")
            raise RuntimeError(f"Erreur de lecture CSV dans '{self.csv_path}' : {exc}") from exc
        except OSError as exc:
            self.logger.write("ERROR", f"Erreur d'entrée/sortie durant la lecture CSV : {exc}")
            raise RuntimeError(f"Erreur de lecture sur '{self.csv_path}' : {exc}") from exc

    @staticmethod
    def _simulate_operation(operation: str, target: str) -> str:
        if operation.upper() == "FAIL":
            raise RuntimeError(f"Échec simulé de l'opération '{operation}' sur '{target}'")
        return f"{operation.upper()}({target}) exécuté"

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        if self.logger is not None:
            try:
                if exc_type is None:
                    self.logger.write("INFO", f"Fin normale du traitement du lot '{self.csv_path}'.")
                else:
                    self.logger.write(
                        "ERROR",
                        f"Fin avec erreur ({exc_type.__name__}: {exc_value}) pour '{self.csv_path}'.",
                    )
            except RuntimeError:
                pass

        if self._stack is not None:
            self._stack.close()
            self._stack = None

        return False


def create_sample_csv(csv_path: Path) -> None:
    rows = [
        {"operation": "sync", "target": "serveur-01"},
        {"operation": "backup", "target": "base-clients"},
        {"operation": "FAIL", "target": "service-paiement"},
        {"operation": "cleanup", "target": "cache-temp"},
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["operation", "target"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    sample_csv = Path("operations.csv")
    log_file = Path("journal.log")
    create_sample_csv(sample_csv)

    try:
        with BatchProcessor(sample_csv, log_file) as batch:
            batch.process_rows()
    except Exception as err:
        print(f"[ARRÊT] Traitement interrompu : {err}")

    print("\n--- Contenu de journal.log ---")
    if log_file.exists():
        print(log_file.read_text(encoding="utf-8"))