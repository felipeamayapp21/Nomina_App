"""Validadores de entrada para ids, meses y fechas."""
import re
from datetime import date

_ID_VALIDO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_MES_VALIDO = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
_FECHA_VALIDA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def es_employee_id_valido(valor: str) -> bool:
    return bool(valor) and bool(_ID_VALIDO.match(valor))


def es_mes_valido(valor: str) -> bool:
    return bool(valor) and bool(_MES_VALIDO.match(valor))


def es_fecha_valida(valor: str) -> bool:
    if not valor or not _FECHA_VALIDA.match(valor):
        return False
    try:
        date.fromisoformat(valor)
        return True
    except ValueError:
        return False
