from datetime import date
import os
import json

SMLMV = 1_750_905
AUXILIO_TRANSPORTE = 249_095

DIVISOR_HORAS = 220
DIVISOR_HORAS_210 = 210
FECHA_CAMBIO_JORNADA = date(2026, 7, 15)

HORA_INICIO_NOCTURNO = 19
RECARGO_NOCTURNO = 0.35
RECARGO_DOMINICAL = 0.90
HORA_EXTRA_DIURNA = 0.25
HORA_EXTRA_NOCTURNA = 0.75
DEDUCCION_SALUD = 0.04
DEDUCCION_PENSION = 0.04

FECHA_TRANSICION_DIVISOR = date(2026, 7, 15)

# FIX: la transición del recargo dominical/festivo es el 1 de julio de
# cada año (Ley 2466 de 2025, art. 20), no el 15 (esa fecha corresponde
# al cambio de jornada de la Ley 2101/2021, una norma distinta).
FECHA_TRANSICION_DOMINICAL_90 = date(2026, 7, 1)
FECHA_TRANSICION_DOMINICAL_100 = date(2027, 7, 1)

# NOTA: el 13 de julio de 2026 ya NO va aquí. Es un festivo nacional
# real (Ley 2578 de 2026, trasladado del 9 de julio por Ley Emiliani) y
# ahora lo reconoce obtener_festivos() en festivos.py, correctamente
# clasificado como tipo_dia="festivo" en vez de "dominical por decreto".
DOMINICALES_POR_DECRETO = []

DEFAULTS = {
    "smlmv": SMLMV,
    "auxilio_transporte": AUXILIO_TRANSPORTE,
    "divisor_horas_antes_julio": DIVISOR_HORAS,
    "divisor_horas_desde_julio": DIVISOR_HORAS_210,
    "fecha_cambio_jornada": FECHA_CAMBIO_JORNADA.isoformat(),
    "hora_inicio_nocturno": HORA_INICIO_NOCTURNO,
    "recargo_nocturno": RECARGO_NOCTURNO,
    "recargo_dominical": RECARGO_DOMINICAL,
    "hora_extra_diurna": HORA_EXTRA_DIURNA,
    "hora_extra_nocturna": HORA_EXTRA_NOCTURNA,
    "umbral_horas_extra_dia": 8,
    "deduccion_salud": DEDUCCION_SALUD,
    "deduccion_pension": DEDUCCION_PENSION,
    "smtp_host": os.environ.get("NOMINA_SMTP_HOST", ""),
    "smtp_port": int(os.environ.get("NOMINA_SMTP_PORT", "587")),
    "smtp_user": os.environ.get("NOMINA_SMTP_USER", ""),
    "smtp_password": os.environ.get("NOMINA_SMTP_PASSWORD", ""),
    "smtp_from": os.environ.get("NOMINA_SMTP_FROM", ""),
}


def get_config():
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    path = os.path.join(data_dir, "config", "parametros.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            disk = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        disk = {}
    merged = {**DEFAULTS, **disk}
    for key in ("smtp_host", "smtp_port", "smtp_user", "smtp_password", "smtp_from"):
        env_key = f"NOMINA_{key.upper()}"
        env_val = os.environ.get(env_key)
        if env_val:
            merged[key] = int(env_val) if key == "smtp_port" else env_val
    return merged