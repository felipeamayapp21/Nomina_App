"""Country configuration module — loads and merges country-specific labor settings."""
import os
import json
from datetime import date
from utils.storage import leer_json

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
PAISES_DIR = os.path.join(DATA_DIR, "paises")
PAIS_ACTUAL_PATH = os.path.join(DATA_DIR, "config", "pais_actual.json")

DEFAULTS = {
    "divisor_horas_antes": 220,
    "divisor_horas_desde": 210,
    "fecha_cambio_jornada": "2026-07-15",
    "hora_inicio_nocturno": 19,
    "recargo_nocturno": 0.35,
    "recargo_dominical_transitorio": 0.90,
    "recargo_dominical_final": 1.00,
    "fecha_transicion_dominical_90": "2026-07-01",
    "fecha_transicion_dominical_100": "2027-07-01",
    "hora_extra_diurna": 0.25,
    "hora_extra_nocturna": 0.75,
    "deduccion_salud": 0.04,
    "deduccion_pension": 0.04,
    "smlmv": 1_750_905,
    "auxilio_transporte": 249_095,
    "umbral_horas_extra_dia": 8,
    "dia_descanso_default": 6,
    "moneda": "COP",
    "simbolo": "$",
}


def listar_paises():
    os.makedirs(PAISES_DIR, exist_ok=True)
    paises = []
    for fname in sorted(os.listdir(PAISES_DIR)):
        if fname.endswith(".json"):
            data = leer_json(os.path.join(PAISES_DIR, fname))
            paises.append({
                "codigo": data.get("codigo", fname.replace(".json", "")),
                "nombre": data.get("nombre", fname.replace(".json", "")),
            })
    return paises


def cargar_pais(codigo):
    path = os.path.join(PAISES_DIR, f"{codigo}.json")
    data = leer_json(path)
    if not data:
        return dict(DEFAULTS)
    config = {}
    for key, default_val in DEFAULTS.items():
        config[key] = data.get(key, default_val)
    for key in ("moneda", "simbolo", "codigo", "nombre", "ley_laboral"):
        if key in data:
            config[key] = data[key]
    if "festivos" in data:
        config["festivos"] = data["festivos"]
    return config


def get_pais_actual():
    data = leer_json(PAIS_ACTUAL_PATH)
    if data and "pais" in data:
        return cargar_pais(data["pais"])
    return cargar_pais("CO")


def set_pais_actual(codigo):
    from utils.storage import escribir_json
    os.makedirs(os.path.dirname(PAIS_ACTUAL_PATH), exist_ok=True)
    escribir_json(PAIS_ACTUAL_PATH, {"pais": codigo})


def get_config_pais(pais_override=None):
    if pais_override:
        return cargar_pais(pais_override)
    return get_pais_actual()


def festivos_para_pais(codigo_pais, year):
    config = cargar_pais(codigo_pais)
    festivos_data = config.get("festivos", {})
    festivos = set()

    for f in festivos_data.get("fijos", []):
        desde = f.get("desde_anio", 1)
        if year >= desde:
            festivos.add(date(year, f["mes"], f["dia"]))

    for f in festivos_data.get("trasladables", []):
        desde = f.get("desde_anio", 1)
        if year >= desde:
            raw = date(year, f["mes"], f["dia"])
            festivos.add(_trasladar_a_lunes(raw))

    pascua = _calcular_pascua(year)
    festivos.add(pascua)
    for f in festivos_data.get("pascuables", []):
        dt = pascua + __import__("datetime").timedelta(days=f["offset"])
        if f.get("trasladar_lunes", False):
            dt = _trasladar_a_lunes(dt)
        festivos.add(dt)

    return festivos


def _trasladar_a_lunes(fecha):
    if fecha.weekday() == 0:
        return fecha
    from datetime import timedelta
    dias = (7 - fecha.weekday()) % 7
    return fecha + timedelta(days=dias)


def _calcular_pascua(year):
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, mes, dia)
