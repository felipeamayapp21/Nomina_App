"""Alertas de fechas clave laborales colombianas."""
from datetime import date, timedelta


def calcular_alertas(fecha_hoy: date, fecha_ingreso: date) -> list[dict]:
    year = fecha_hoy.year
    alertas = []

    cesantias = date(year, 2, 14)
    alertas.append({
        "titulo": "Consignación de cesantías",
        "fecha": cesantias,
        "dias_restantes": (cesantias - fecha_hoy).days,
        "descripcion": (
            "El empleador debe consignar tus cesantías al fondo antes "
            "de esta fecha. Si no lo hace, paga intereses de mora."
        ),
        "icono": "bi-piggy-bank",
        "urgencia": _urgencia(cesantias, fecha_hoy),
    })

    intereses = date(year + 1 if fecha_hoy.month >= 2 else year, 1, 31)
    alertas.append({
        "titulo": "Pago de intereses cesantías",
        "fecha": intereses,
        "dias_restantes": (intereses - fecha_hoy).days,
        "descripcion": (
            "El empleador debe pagar los intereses de cesantías "
            "correspondientes al año anterior."
        ),
        "icono": "bi-cash-coin",
        "urgencia": _urgencia(intereses, fecha_hoy),
    })

    prima_1 = date(year, 6, 30)
    alertas.append({
        "titulo": "Prima semestral (1er semestre)",
        "fecha": prima_1,
        "dias_restantes": (prima_1 - fecha_hoy).days,
        "descripcion": (
            "El empleador debe pagar la prima de servicios del primer "
            "semestre (enero–junio)."
        ),
        "icono": "bi-currency-dollar",
        "urgencia": _urgencia(prima_1, fecha_hoy),
    })

    prima_2 = date(year, 12, 20)
    alertas.append({
        "titulo": "Prima semestral (2do semestre)",
        "fecha": prima_2,
        "dias_restantes": (prima_2 - fecha_hoy).days,
        "descripcion": (
            "El empleador debe pagar la prima de servicios del segundo "
            "semestre (julio–diciembre)."
        ),
        "icono": "bi-currency-dollar",
        "urgencia": _urgencia(prima_2, fecha_hoy),
    })

    hoy_anos = (fecha_hoy - fecha_ingreso).days / 365.25
    anios_trabajados = int(hoy_anos)
    fecha_vacaciones = fecha_ingreso.replace(year=fecha_ingreso.year + anios_trabajados)
    if fecha_vacaciones <= fecha_hoy:
        fecha_vacaciones = fecha_ingreso.replace(
            year=fecha_ingreso.year + anios_trabajados + 1
        )
    alertas.append({
        "titulo": "Vacaciones",
        "fecha": fecha_vacaciones,
        "dias_restantes": (fecha_vacaciones - fecha_hoy).days,
        "descripcion": (
            f"Te corresponden {15 + anios_trabajados} días de vacaciones "
            f"por {anios_trabajados} año(s) trabajado(s)."
        ),
        "icono": "bi-umbrella",
        "urgencia": _urgencia(fecha_vacaciones, fecha_hoy),
    })

    return sorted(alertas, key=lambda x: x["dias_restantes"])


def _urgencia(fecha_objetivo: date, fecha_hoy: date) -> str:
    dias = (fecha_objetivo - fecha_hoy).days
    if dias < 0:
        return "vencida"
    if dias < 15:
        return "alta"
    if dias < 30:
        return "media"
    return "normal"
