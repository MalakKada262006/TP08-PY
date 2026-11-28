from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import datetime
import threading
import time

print_lock = threading.Lock()


class RemoteService:
    def __init__(self, name: str) -> None:
        self.name = name

    def __enter__(self):
        with print_lock:
            print(f"[{datetime.now()}] [{threading.current_thread().name}] Ouverture {self.name}")
        return self

    def execute_task(self, duration: float) -> str:
        time.sleep(duration)
        return f"Résultat de {self.name}"

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        with print_lock:
            print(f"[{datetime.now()}] [{threading.current_thread().name}] Fermeture {self.name}")
        return False


def worker(service_name: str, duration: float, log_path: str) -> str:
    with ExitStack() as stack:
        log_f = stack.enter_context(open(log_path, "a", encoding="utf-8"))
        srv = stack.enter_context(RemoteService(service_name))
        result = srv.execute_task(duration)
        with print_lock:
            log_f.write(f"[{datetime.now()}] {result}\n")
        return result


if __name__ == "__main__":
    services = [("Service A", 0.2), ("Service B", 0.4), ("Service C", 0.1)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(worker, name, delay, "parallel_log.txt") for name, delay in services]
        for fut in futures:
            print(fut.result())