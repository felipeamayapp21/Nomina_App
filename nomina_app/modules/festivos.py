from datetime import date, timedelta
import config


def calcular_pascua(year: int) -> date:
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


def trasladar_a_lunes(fecha: date) -> date:
    if fecha.weekday() == 0:
        return fecha
    dias = (7 - fecha.weekday()) % 7
    return fecha + timedelta(days=dias)


def obtener_festivos_colombia(year: int) -> set[date]:
    festivos = set()

    fijos = [
        date(year, 1, 1),
        date(year, 5, 1),
        date(year, 7, 20),
        date(year, 8, 7),
        date(year, 12, 8),
        date(year, 12, 25),
    ]
    festivos.update(fijos)

    trasladables = [
        date(year, 1, 6),
        date(year, 3, 19),
        date(year, 6, 29),
        date(year, 8, 15),
        date(year, 10, 12),
        date(year, 11, 1),
        date(year, 11, 11),
    ]

    if year >= 2026:
        trasladables.append(date(year, 7, 9))

    for f in trasladables:
        festivos.add(trasladar_a_lunes(f))

    pascua = calcular_pascua(year)
    festivos.add(pascua)
    festivos.add(pascua - timedelta(days=3))
    festivos.add(pascua - timedelta(days=2))
    festivos.add(trasladar_a_lunes(pascua + timedelta(days=40)))
    festivos.add(trasladar_a_lunes(pascua + timedelta(days=60)))
    festivos.add(trasladar_a_lunes(pascua + timedelta(days=68)))

    return festivos


def _festivos_desde_config(year: int, festivos_cfg: dict) -> set[date]:
    festivos = set()
    for f in festivos_cfg.get("fijos", []):
        desde = f.get("desde_anio", 1)
        if year >= desde:
            festivos.add(date(year, f["mes"], f["dia"]))
    for f in festivos_cfg.get("trasladables", []):
        desde = f.get("desde_anio", 1)
        if year >= desde:
            raw = date(year, f["mes"], f["dia"])
            festivos.add(trasladar_a_lunes(raw))
    pascua = calcular_pascua(year)
    festivos.add(pascua)
    for f in festivos_cfg.get("pascuables", []):
        dt = pascua + timedelta(days=f["offset"])
        if f.get("trasladar_lunes", False):
            dt = trasladar_a_lunes(dt)
        festivos.add(dt)
    return festivos


def obtener_festivos(year: int, pais_config=None) -> set[date]:
    if pais_config and "festivos" in pais_config:
        return _festivos_desde_config(year, pais_config["festivos"])
    return obtener_festivos_colombia(year)


def es_dominical_por_decreto(fecha: date) -> bool:
    return fecha in config.DOMINICALES_POR_DECRETO


def es_domingo_o_festivo(fecha: date, dia_descanso: int = 6, pais_config=None) -> bool:
    if fecha.weekday() == dia_descanso:
        return True
    if es_dominical_por_decreto(fecha):
        return True
    return fecha in obtener_festivos(fecha.year, pais_config)