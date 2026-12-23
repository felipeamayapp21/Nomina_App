import json
import os
import threading
from pathlib import Path

_lock = threading.Lock()

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def leer_json(ruta, default=None):
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default if default is not None else {}


def escribir_json(ruta, datos):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with _lock:
        tmp = ruta.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
        tmp.replace(ruta)


def listar_empleados(data_dir=None):
    """Devuelve {id: nombre} de todos los empleados registrados."""
    path = Path(data_dir or DATA_DIR) / "employees"
    path.mkdir(parents=True, exist_ok=True)
    result = {}
    for fname in sorted(os.listdir(path)):
        if fname.endswith(".json"):
            emp = leer_json(path / fname)
            if emp.get("id"):
                result[emp["id"]] = emp.get("nombre", emp["id"])
    return result


def existe_jornada(employee_id, fecha, data_dir=None):
    """True si ya hay una jornada registrada para esa fecha exacta."""
    path = Path(data_dir or DATA_DIR) / "jornadas" / employee_id / f"{fecha[:7]}.json"
    data = leer_json(path)
    return fecha in data
