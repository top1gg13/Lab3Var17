import hashlib
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path


LEVELS = ("Лёгкая", "Средняя", "Сложная")


# Находит файл статистики рядом с main.py.
def statistics_path():
    return Path(__file__).resolve().parents[1] / "statistics.json"


# Создаёт нулевую статистику для всех уровней.
def empty_statistics():
    return {level: (0, None) for level in LEVELS}


# Защищает файл от одновременного обновления из двух процессов.
@contextmanager
def statistics_lock(path):
    # A second application window must finish reading and saving before we write.
    name = hashlib.sha256(os.fsencode(os.path.normcase(path))).hexdigest()
    lock_path = Path(tempfile.gettempdir()) / f"lab3var17-{name}.lock"
    with lock_path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        yield


# Читает JSON и проверяет счётчики и рекорды.
def read_statistics(path):
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    result = {}
    for level in LEVELS:
        entry = data.get(level) if isinstance(data, dict) else None
        if not isinstance(entry, dict):
            raise ValueError(f"Нет данных для уровня {level}")
        played = entry.get("played")
        best = entry.get("best_seconds")
        if type(played) is not int or played < 0:
            raise ValueError(f"Неверное число партий для уровня {level}")
        if best is not None and (type(best) is not int or best < 0 or not played):
            raise ValueError(f"Неверное лучшее время для уровня {level}")
        result[level] = (played, best)
    return result


# Записывает данные во временный файл и заменяет основной.
def save_statistics(path, result):
    data = {
        level: {"played": played, "best_seconds": best}
        for level, (played, best) in result.items()
    }
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=".statistics-", suffix=".tmp", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


# Загружает статистику или создаёт файл с нулями.
def load_statistics():
    path = statistics_path()
    with statistics_lock(path):
        try:
            return read_statistics(path)
        except FileNotFoundError:
            result = empty_statistics()
            save_statistics(path, result)
            return result


# Учитывает завершённую партию и обновляет рекорд при победе.
def record_result(level, winning_seconds):
    path = statistics_path()
    try:
        with statistics_lock(path):
            try:
                result = read_statistics(path)
            except FileNotFoundError:
                result = empty_statistics()
            played, best = result[level]
            if winning_seconds is not None and (best is None or winning_seconds < best):
                best = winning_seconds
            result[level] = (played + 1, best)
            save_statistics(path, result)
    except (OSError, ValueError):
        return False
    return True
