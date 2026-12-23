"""Parser de horarios desde mensajes de WhatsApp."""
import re
from datetime import date, time

MESES = {
    "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
    "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12,
}

DIAS_SEMANA = {
    "lunes": 0, "martes": 1, "miércoles": 2, "miercoles": 2,
    "jueves": 3, "viernes": 4, "sábado": 5, "sabado": 5, "domingo": 6,
}

_MINUTO_DIA = 24 * 60
_MINUTO_TARDE = 12 * 60


def parsear_hora(texto: str) -> time:
    texto = texto.strip().replace(":", "")
    if len(texto) <= 2:
        h = int(texto)
        m = 0
    else:
        h, m = int(texto[:-2]), int(texto[-2:])
    if 1 <= h <= 5:
        h += 12
    return time(h, m)


def _a_minutos(t: time) -> int:
    return t.hour * 60 + t.minute


def _a_hora(minutos: int) -> time:
    return time(minutos // 60 % 24, minutos % 60)


def _leer_hora(texto: str) -> time:
    match = re.match(r"\d{1,4}(?::\d{1,2})?", texto.strip())
    if not match:
        raise ValueError(f"Hora invalida: {texto}")
    return parsear_hora(match.group(0))


def parsear_bloque(texto: str) -> list[tuple[time, time]]:
    partes = texto.strip().split("/")
    crudos = []
    for parte in partes:
        ini_s, fin_s = parte.split("-", 1)
        crudos.append((_leer_hora(ini_s), _leer_hora(fin_s)))

    bloques = []
    fin_anterior = None
    for ini, fin in crudos:
        inicio_min = _a_minutos(ini)
        fin_min = _a_minutos(fin)

        if fin_anterior is not None and inicio_min <= fin_anterior:
            tarde = inicio_min + _MINUTO_TARDE
            if fin_anterior < tarde < _MINUTO_DIA:
                inicio_min = tarde

        if fin_min <= inicio_min:
            candidato = fin_min + _MINUTO_TARDE
            if (inicio_min < candidato < _MINUTO_DIA
                    and candidato - inicio_min <= _MINUTO_TARDE):
                fin_min = candidato

        bloques.append((_a_hora(inicio_min), _a_hora(fin_min)))
        fin_anterior = fin_min
    return bloques


def extraer_turnos(texto_whatsapp: str, nombre_empleado: str) -> list[dict]:
    turnos = []
    fecha_actual = None
    nombre_lower = nombre_empleado.lower()

    lineas = texto_whatsapp.strip().split("\n")
    for linea in lineas:
        linea = linea.strip()

        match_fecha = re.match(
            r"\*?(\w+)\s+(\d{1,2})-(\d{1,2})-(\d{2,4})\*?", linea, re.IGNORECASE
        )
        if match_fecha:
            dia_s, dd, mm, yy = match_fecha.groups()
            yy = int(yy) if int(yy) > 100 else 2000 + int(yy)
            try:
                fecha_actual = date(yy, int(mm), int(dd))
            except ValueError:
                continue
            linea = linea[match_fecha.end():].strip()
            if not linea:
                continue

        if nombre_lower in linea.lower() or "@" in linea:
            continue

        if fecha_actual and re.match(r"\d{1,2}[:\d]*-[\d:]+", linea):
            try:
                bloques = parsear_bloque(linea)
                turnos.append({
                    "fecha": fecha_actual.isoformat(),
                    "bloques": [
                        {"inicio": b[0].strftime("%H:%M"), "fin": b[1].strftime("%H:%M")}
                        for b in bloques
                    ],
                })
                fecha_actual = None
            except Exception:
                continue

    return turnos
