from datetime import date
import config


def _dias_entre(fecha1: date, fecha2: date) -> int:
    return (fecha2 - fecha1).days


def _salario_diario(salario: float) -> float:
    return salario / 30


def calcular_liquidacion(datos: dict) -> dict:
    salario = datos["salario_base"]
    fecha_ingreso = date.fromisoformat(datos["fecha_ingreso"])
    fecha_retiro = date.fromisoformat(datos["fecha_retiro"])
    tipo_retiro = datos.get("tipo_retiro", "renuncia")

    dias_totales = _dias_entre(fecha_ingreso, fecha_retiro)
    sd = _salario_diario(salario)

    anio_actual = fecha_retiro.year
    inicio_anio = date(anio_actual, 1, 1)
    inicio_semestre = date(anio_actual, 7, 1) if fecha_retiro.month >= 7 else date(anio_actual, 1, 1)
    fin_semestre = date(anio_actual, 6, 30) if inicio_semestre.month == 1 else date(anio_actual, 12, 31)

    dias_anio = _dias_entre(max(inicio_anio, fecha_ingreso), fecha_retiro)
    dias_semestre = _dias_entre(max(inicio_semestre, fecha_ingreso), fecha_retiro)

    prima = round(salario * dias_semestre / 360)
    cesantias = round(salario * dias_anio / 360)
    intereses_cesantias = round(cesantias * 0.12 * dias_anio / 360)
    vacaciones = round(salario * dias_anio / 720)
    salario_pendiente = round(sd * fecha_retiro.day)

    indemnizacion = 0
    if tipo_retiro == "despido_sin_justa_causa":
        if dias_totales < 365:
            indemnizacion = round(sd * 30 * (dias_totales / 365))
        elif dias_totales <= 730:
            indemnizacion = round(sd * 30)
        else:
            anios_adicionales = (dias_totales - 365) / 365
            indemnizacion = round(sd * (30 + 20 * min(anios_adicionales, 1)))

    total_bruto = prima + cesantias + intereses_cesantias + vacaciones + salario_pendiente + indemnizacion
    deduccion_salud = round(total_bruto * 0.04)
    deduccion_pension = round(total_bruto * 0.04)
    deducciones = deduccion_salud + deduccion_pension
    total_neto = total_bruto - deducciones

    return {
        "fecha_ingreso": datos["fecha_ingreso"],
        "fecha_retiro": datos["fecha_retiro"],
        "tipo_retiro": tipo_retiro,
        "dias_totales": dias_totales,
        "dias_semestre": dias_semestre,
        "dias_anio": dias_anio,
        "salario_base": salario,
        "salario_diario": round(sd),
        "prima": prima,
        "cesantias": cesantias,
        "intereses_cesantias": intereses_cesantias,
        "vacaciones": vacaciones,
        "salario_pendiente": salario_pendiente,
        "indemnizacion": indemnizacion,
        "total_bruto": round(total_bruto),
        "deduccion_salud": deduccion_salud,
        "deduccion_pension": deduccion_pension,
        "deducciones": deducciones,
        "total_neto": round(total_neto),
    }


def simular_fecha(datos: dict, fecha_objetivo: str) -> dict:
    datos = dict(datos)
    datos["fecha_retiro"] = fecha_objetivo
    return calcular_liquidacion(datos)


def generar_carta(datos: dict) -> str:
    nombre = datos.get("nombre", "[Nombre del empleado]")
    cargo = datos.get("cargo", "[Cargo]")
    empresa = datos.get("empresa", "[Nombre de la empresa]")
    ciudad = datos.get("ciudad", "[Ciudad]")
    fecha_retiro = datos.get("fecha_retiro", "")
    fecha_ingreso = datos.get("fecha_ingreso", "")

    carta = f"""{ciudad}, {fecha_retiro}

Señores
{empresa}
Ciudad

Ref: Renuncia voluntaria al cargo de {cargo}

Reciban un cordial saludo.

Por medio de la presente, yo, {nombre}, identificado(a) con cédula de ciudadanía
{datos.get("cedula", "[Cédula]")}, de manera voluntaria y libre presento renuncia formal
al cargo de {cargo} que vengo desempeñando en {empresa} desde el {fecha_ingreso},
a partir del día {fecha_retiro}, de conformidad con lo establecido en el artículo 47
del Código Sustantivo del Trabajo.

Agradezco la oportunidad laboral brindada durante este tiempo y solicito
respetuosamente se realice la liquidación de mis prestaciones sociales conforme
a la ley, así como la expedición de la carta de recomendación laboral.

Quedo atento(a) a las instrucciones para la entrega del cargo, dotación y
demás elementos a mi cargo.

Atentamente,


____________________________
{nombre}
C.C. {datos.get("cedula", "[Cédula]")}"""
    return carta
