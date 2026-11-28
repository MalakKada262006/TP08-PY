import logging
from contextlib import contextmanager
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("resource_manager")


@contextmanager
def logged_temp_file(filename: str = "logged_temp.txt"):
    path = Path(filename)
    logger.info("Ouverture du fichier temporaire : %s", path)
    f = path.open("w", encoding="utf-8")
    try:
        yield f
    except Exception as exc:
        logger.error("Erreur durant l'utilisation de %s : %s", path, exc)
        raise
    finally:
        if not f.closed:
            f.close()
        if path.exists():
            path.unlink()
        logger.info("Fermeture et suppression de : %s", path)


if __name__ == "__main__":
    with logged_temp_file() as f:
        f.write("Ligne journalisée\n")