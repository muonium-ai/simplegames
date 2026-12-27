"""Small, display-independent helpers shared by game entry points."""
from contextlib import suppress
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


def read_progress(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_progress(path, **values):
    """Replace the file only once the complete JSON has been written."""
    path = Path(path)
    data = read_progress(path)
    data.update(values)
    temp = None
    try:
        with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as stream:
            temp = Path(stream.name)
            json.dump(data, stream)
        temp.replace(path)
        return True
    except OSError:
        return False
    finally:
        if temp is not None:
            with suppress(OSError):
                temp.unlink(missing_ok=True)


def load_level(path, cap):
    try:
        level = int(read_progress(path).get("highest_level", 1))
    except (TypeError, ValueError, OverflowError):
        return 1
    return max(1, min(cap, level))


def save_level(path, level, cap):
    return save_progress(path, highest_level=max(1, min(cap, int(level))))


@dataclass(frozen=True)
class RoundStats:
    game: str
    outcome: str
    elapsed: float
    metrics: dict[str, int]
    solver: str | None = None

    def report(self, as_json=False):
        if as_json:
            print(json.dumps(asdict(self)), flush=True)
        else:
            details = ", ".join(f"{key} {value}" for key, value in self.metrics.items())
            print(f"[{self.game}] {self.outcome} in {self.elapsed:.2f}s — {details}", flush=True)
