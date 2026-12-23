from datetime import date
import calendar
import os
from modules.festivos import obtener_festivos, es_dominical_por_decreto
from utils.storage import leer_json
import config

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _cfg(pais_config=None):
    if pais_config:
        return pais_config
    return config.get_config()


def _fecha(fecha_str):
    if isinstance(fecha_str, str):
        return date.fromisoformat(fecha_str)
    return fecha_str


def valor_hora(salario: float, fecha: date,
               divisor_antes: int = 220,
               divisor_desde: int = 210,
               fecha_cambio: date = config.FECHA_CAMBIO_JORNADA,
               pais_config=None) -> float:
    pc = _cfg(pais_config)
    da = pc.get("divisor_horas_antes", divisor_antes)
    dd = pc.get("divisor_horas_desde", divisor_desde)
    fc = _fecha(pc.get("fecha_cambio_jornada", fecha_cambio))
    if fecha >= fc:
        divisor = dd
    else:
        divisor = da
    return salario / divisor


def recargo_dominical_festivo(fecha: date, pais_config=None) -> float:
    pc = _cfg(pais_config)
    f100 = _fecha(pc.get("fecha_transicion_dominical_100", config.FECHA_TRANSICION_DOMINICAL_100))
    f90 = _fecha(pc.get("fecha_transicion_dominical_90", config.FECHA_TRANSICION_DOMINICAL_90))
    if fecha >= f100:
        return pc.get("recargo_dominical_final", 1.00)
    if fecha >= f90:
        return pc.get("recargo_dominical_transitorio", 0.90)
    return 0.80


def procesar_bloque(inicio: str, fin: str, salario: float, fecha: date, pais_config=None) -> dict:
    pc = _cfg(pais_config)
    h1, m1 = map(int, inicio.split(':'))
    h2, m2 = map(int, fin.split(':'))

    inicio_min = h1 * 60 + m1
    fin_min = h2 * 60 + m2

    if fin_min <= inicio_min:
        fin_min += 24 * 60

    noct_inicio = pc.get("hora_inicio_nocturno", 19) * 60
    madrugada_fin = 6 * 60
    minuto_dia = 24 * 60

    def es_nocturno(t: float) -> bool:
        day_t = t % minuto_dia
        return day_t >= noct_inicio or day_t < madrugada_fin

    limites = {inicio_min, fin_min}
    for dia in range(0, 3):
        for b in (madrugada_fin, noct_inicio, minuto_dia):
            limites.add(dia * minuto_dia + b)
    limites = sorted(l for l in limites if inicio_min <= l <= fin_min)

    horas_diurnas = 0.0
    horas_nocturnas = 0.0
    segmentos = []
    for a, b in zip(limites, limites[1:]):
        horas = (b - a) / 60.0
        if es_nocturno((a + b) / 2.0):
            horas_nocturnas += horas
            segmentos.append({"tipo": "nocturna", "horas": horas})
        else:
            horas_diurnas += horas
            segmentos.append({"tipo": "diurna", "horas": horas})

    return {
        "inicio": inicio,
        "fin": fin,
        "horas_diurnas": round(horas_diurnas, 2),
        "horas_nocturnas": round(horas_nocturnas, 2),
        "segmentos": segmentos,
    }


def _minutos(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _calcular_pago(vh: float, recargo_df: float,
                   ord_d: float, ord_n: float,
                   extra_d: float, extra_n: float,
                   pais_config=None) -> float:
    pc = _cfg(pais_config)
    p = 0.0
    p += ord_d * vh * (1 + recargo_df)
    p += ord_n * vh * (1 + recargo_df + pc.get("recargo_nocturno", 0.35))
    p += extra_d * vh * (1 + recargo_df + pc.get("hora_extra_diurna", 0.25))
    p += extra_n * vh * (1 + recargo_df + pc.get("hora_extra_nocturna", 0.75))
    return round(p, 2)


def calcular_dia(fecha: date, bloques: list[dict], salario: float,
                 horas_ordinarias_dia: float = 8,
                 divisor_antes: int = 220,
                 divisor_desde: int = 210,
                 fecha_cambio: date = config.FECHA_CAMBIO_JORNADA,
                 dia_descanso: int = 6,
                 pais_config=None) -> dict:
    vh = valor_hora(salario, fecha, divisor_antes, divisor_desde, fecha_cambio, pais_config)
    festivos = obtener_festivos(fecha.year, pais_config)
    es_festivo_real = fecha in festivos
    pc = _cfg(pais_config)
    es_domingo = fecha.weekday() == dia_descanso
    es_dom_o_fest = es_festivo_real or es_domingo or es_dominical_por_decreto(fecha)

    recargo_df = recargo_dominical_festivo(fecha, pais_config) if es_dom_o_fest else 0.0

    noct_inicio = pc.get("hora_inicio_nocturno", 19) * 60
    madrugada_fin = 6 * 60
    noct_fin_wrap = 24 * 60 + madrugada_fin

    total_diurnas = 0.0
    total_nocturnas = 0.0
    bloques_procesados = []

    for b in bloques:
        proc = procesar_bloque(b["inicio"], b["fin"], salario, fecha, pais_config)
        total_diurnas += proc["horas_diurnas"]
        total_nocturnas += proc["horas_nocturnas"]
        bloques_procesados.append(proc)

    total_horas = round(total_diurnas + total_nocturnas, 2)

    umbral = horas_ordinarias_dia
    if umbral is None or umbral <= 0:
        umbral = pc.get("umbral_horas_extra_dia", 8)
    if umbral is None or umbral <= 0 or umbral >= total_horas:
        umbral = total_horas

    cuota = umbral
    ord_diurnas = 0.0
    ord_nocturnas = 0.0
    extra_diurnas = 0.0
    extra_nocturnas = 0.0
    orden = sorted(range(len(bloques_procesados)), key=lambda i: _minutos(bloques[i]["inicio"]))
    for i in orden:
        for seg in bloques_procesados[i]["segmentos"]:
            h = seg["horas"]
            ordinarias = min(cuota, h)
            cuota -= ordinarias
            extra = h - ordinarias
            if seg["tipo"] == "diurna":
                ord_diurnas += ordinarias
                extra_diurnas += extra
            else:
                ord_nocturnas += ordinarias
                extra_nocturnas += extra

    ord_diurnas = round(ord_diurnas, 2)
    ord_nocturnas = round(ord_nocturnas, 2)
    extra_diurnas = round(extra_diurnas, 2)
    extra_nocturnas = round(extra_nocturnas, 2)

    total_pago = _calcular_pago(vh, recargo_df,
                                ord_diurnas, ord_nocturnas,
                                extra_diurnas, extra_nocturnas,
                                pais_config)

    pago_salario_horas = round((ord_diurnas + ord_nocturnas) * vh, 2)
    pago_recargo_nocturno = round(ord_nocturnas * vh * pc.get("recargo_nocturno", 0.35), 2)
    pago_recargo_dominical = round(total_horas * vh * recargo_df, 2)
    pago_horas_extras = round(
        extra_diurnas * vh * (1 + pc.get("hora_extra_diurna", 0.25))
        + extra_nocturnas * vh * (1 + pc.get("hora_extra_nocturna", 0.75)), 2)
    pago_recargos_extras = round(pago_recargo_nocturno + pago_recargo_dominical + pago_horas_extras, 2)

    sum_prop = 0.0
    for proc in bloques_procesados:
        if total_horas > 0:
            prop = (proc["horas_diurnas"] + proc["horas_nocturnas"]) / total_horas
            proc["pago"] = round(total_pago * prop, 2)
            sum_prop += proc["pago"]
        else:
            proc["pago"] = 0.0

    diff = round(total_pago - sum_prop, 2)
    if bloques_procesados and abs(diff) > 0.01:
        bloques_procesados[-1]["pago"] = round(bloques_procesados[-1]["pago"] + diff, 2)

    if es_festivo_real:
        tipo_dia = "festivo"
    elif es_domingo or es_dominical_por_decreto(fecha):
        tipo_dia = "dominical"
    else:
        tipo_dia = "normal"

    return {
        "fecha": fecha.isoformat(),
        "tipo_dia": tipo_dia,
        "bloques": bloques_procesados,
        "horas_total": total_horas,
        "horas_diurnas": round(total_diurnas, 2),
        "horas_nocturnas": round(total_nocturnas, 2),
        "horas_ordinarias": round(ord_diurnas + ord_nocturnas, 2),
        "horas_extra": round(extra_diurnas + extra_nocturnas, 2),
        "horas_extra_diurnas": round(extra_diurnas, 2),
        "horas_extra_nocturnas": round(extra_nocturnas, 2),
        "valor_hora": round(vh, 2),
        "pago_salario_horas": pago_salario_horas,
        "pago_recargo_nocturno": pago_recargo_nocturno,
        "pago_recargo_dominical": pago_recargo_dominical,
        "pago_horas_extras": pago_horas_extras,
        "pago_recargos_extras": pago_recargos_extras,
        "pago_bruto": round(total_pago, 0),
        "observaciones": "",
    }


def calcular_mes(employee_id: str, year: int, month: int, salario: float = None,
                 tiene_auxilio: bool = True, pais_config=None) -> dict:
    jornada_path = os.path.join(DATA_DIR, "jornadas", employee_id, f"{year}-{month:02d}.json")

    emp = leer_json(os.path.join(DATA_DIR, "employees", f"{employee_id}.json"))

    pc = _cfg(pais_config)

    if salario is None:
        salario = emp.get("salario_base", pc.get("smlmv", config.SMLMV))
        tiene_auxilio = emp.get("tiene_auxilio_transporte", True)

    params = config.get_config()

    auxilio_global = pc.get("auxilio_transporte", params.get("auxilio_transporte", config.AUXILIO_TRANSPORTE))
    porc_salud_default = pc.get("deduccion_salud", params.get("deduccion_salud", config.DEDUCCION_SALUD))
    porc_pension_default = pc.get("deduccion_pension", params.get("deduccion_pension", config.DEDUCCION_PENSION))

    divisor_antes = pc.get("divisor_horas_antes", params.get("divisor_horas_antes_julio", config.DIVISOR_HORAS))
    divisor_desde = pc.get("divisor_horas_desde", params.get("divisor_horas_desde_julio", config.DIVISOR_HORAS_210))
    fecha_cambio = _fecha(pc.get("fecha_cambio_jornada", params.get("fecha_cambio_jornada", config.FECHA_CAMBIO_JORNADA)))

    auxilio = emp.get("auxilio_transporte", auxilio_global)
    porc_salud = emp.get("deduccion_salud", porc_salud_default)
    porc_pension = emp.get("deduccion_pension", porc_pension_default)
    horas_ordinarias_dia = emp.get("horas_ordinarias_dia", 8)
    dia_descanso = emp.get("dia_descanso", pc.get("dia_descanso_default", 6))

    data = leer_json(jornada_path)

    total_bruto = 0.0
    total_horas = 0.0
    total_horas_ordinarias = 0.0
    total_horas_extra = 0.0
    total_diurnas = 0.0
    total_nocturnas = 0.0
    dias_laborados = 0
    dias_dominicales = 0
    dias_festivos = 0
    horas_dominicales = 0.0
    horas_normales_diurnas = 0.0
    horas_normales_nocturnas = 0.0
    horas_extra_diurnas = 0.0
    horas_extra_nocturnas = 0.0
    detalle_dias = []
    hay_dias_q1 = False
    hay_dias_q2 = False

    for dia_str in sorted(data.keys()):
        dia_data = data[dia_str]
        bloques = dia_data.get("bloques", [])
        if not bloques:
            continue
        if int(dia_str[-2:]) <= 15:
            hay_dias_q1 = True
        else:
            hay_dias_q2 = True
        dia_calc = calcular_dia(
            date.fromisoformat(dia_str),
            bloques,
            salario,
            horas_ordinarias_dia,
            divisor_antes,
            divisor_desde,
            fecha_cambio,
            dia_descanso,
            pais_config,
        )
        total_bruto += dia_calc["pago_bruto"]
        total_horas += dia_calc["horas_total"]
        total_horas_ordinarias += dia_calc["horas_ordinarias"]
        total_horas_extra += dia_calc["horas_extra"]
        horas_extra_diurnas += dia_calc.get("horas_extra_diurnas", 0)
        horas_extra_nocturnas += dia_calc.get("horas_extra_nocturnas", 0)
        total_diurnas += dia_calc["horas_diurnas"]
        total_nocturnas += dia_calc["horas_nocturnas"]
        dias_laborados += 1
        if dia_calc["tipo_dia"] == "dominical":
            dias_dominicales += 1
            horas_dominicales += dia_calc["horas_total"]
        elif dia_calc["tipo_dia"] == "festivo":
            dias_festivos += 1
            horas_dominicales += dia_calc["horas_total"]
        else:
            horas_normales_diurnas += dia_calc["horas_diurnas"]
            horas_normales_nocturnas += dia_calc["horas_nocturnas"]
        detalle_dias.append(dia_calc)

    auxilio_devengado = 0
    if tiene_auxilio and auxilio:
        mitad_auxilio = round(auxilio / 2)
        auxilio_devengado = mitad_auxilio * int(hay_dias_q1) + mitad_auxilio * int(hay_dias_q2)

    salario_quincena = int(salario / 2 + 0.5)
    quincenas_trabajadas = int(hay_dias_q1) + int(hay_dias_q2)
    salario_fijo = salario_quincena * quincenas_trabajadas

    grupos = (
        ([d for d in detalle_dias if int(d["fecha"][-2:]) <= 15], hay_dias_q1),
        ([d for d in detalle_dias if int(d["fecha"][-2:]) > 15], hay_dias_q2),
    )
    total_recargo_nocturno = 0
    total_recargo_dominical = 0
    total_pago_extras = 0

    for grupo, trabajada in grupos:
        if not trabajada or not grupo:
            continue
        n = len(grupo)
        acumulado = 0
        for i, d in enumerate(grupo):
            tope = salario_quincena * (i + 1) // n
            base_dia = tope - acumulado
            acumulado = tope
            d["pago_salario"] = base_dia
            d["pago_bruto"] = round(d["pago_recargos_extras"] + base_dia, 0)

        g_rec = round(sum(d["pago_recargo_nocturno"] for d in grupo))
        g_dom = round(sum(d["pago_recargo_dominical"] for d in grupo))
        g_ext = round(sum(d["pago_horas_extras"] for d in grupo))
        total_recargo_nocturno += g_rec
        total_recargo_dominical += g_dom
        total_pago_extras += g_ext

        objetivo_q = salario_quincena + g_rec + g_dom + g_ext
        delta_q = objetivo_q - sum(d["pago_bruto"] for d in grupo)
        if abs(delta_q) <= n + 2:
            grupo[-1]["pago_bruto"] += delta_q

    total_bruto = sum(d["pago_bruto"] for d in detalle_dias)

    total_devengado = round(total_bruto + auxilio_devengado)
    base_cotizable = round(total_bruto)
    deduccion_salud = round(base_cotizable * porc_salud)
    deduccion_pension = round(base_cotizable * porc_pension)
    total_deducciones = deduccion_salud + deduccion_pension
    total_neto = total_devengado - total_deducciones

    return {
        "employee_id": employee_id,
        "periodo": f"{year}-{month:02d}",
        "dias_laborados": dias_laborados,
        "total_horas": round(total_horas, 2),
        "horas_ordinarias": round(total_horas_ordinarias, 2),
        "horas_extra": round(total_horas_extra, 2),
        "horas_extra_diurnas": round(horas_extra_diurnas, 2),
        "horas_extra_nocturnas": round(horas_extra_nocturnas, 2),
        "horas_diurnas": round(total_diurnas, 2),
        "horas_nocturnas": round(total_nocturnas, 2),
        "dias_dominicales": dias_dominicales,
        "dias_festivos": dias_festivos,
        "horas_dominicales": round(horas_dominicales, 2),
        "horas_normales_diurnas": round(horas_normales_diurnas, 2),
        "horas_normales_nocturnas": round(horas_normales_nocturnas, 2),
        "salario_base": salario,
        "salario_fijo": salario_fijo,
        "auxilio_transporte": auxilio_devengado,
        "auxilio_mensual": auxilio if (tiene_auxilio and auxilio) else 0,
        "base_cotizable": base_cotizable,
        "pago_recargos_nocturnos": round(total_recargo_nocturno),
        "pago_recargos_dominicales": round(total_recargo_dominical),
        "pago_horas_extras": round(total_pago_extras),
        "total_devengado": total_devengado,
        "deduccion_salud": deduccion_salud,
        "deduccion_pension": deduccion_pension,
        "total_deducciones": total_deducciones,
        "porc_salud": porc_salud,
        "porc_pension": porc_pension,
        "total_bruto": round(total_bruto, 0),
        "total_neto": total_neto,
        "moneda": pc.get("moneda", "COP"),
        "simbolo": pc.get("simbolo", "$"),
        "detalle_dias": detalle_dias,
    }


def _resumir_periodo(dias: list[dict], salario: float,
                     auxilio: float, tiene_auxilio: bool,
                     porc_salud: float, porc_pension: float) -> dict:
    total_bruto = 0.0
    total_horas = 0.0
    total_horas_ordinarias = 0.0
    total_horas_extra = 0.0
    horas_extra_diurnas = 0.0
    horas_extra_nocturnas = 0.0
    total_diurnas = 0.0
    total_nocturnas = 0.0
    dias_laborados = 0
    dias_dominicales = 0
    dias_festivos = 0
    horas_dominicales = 0.0

    for d in dias:
        total_bruto += d["pago_bruto"]
        total_horas += d["horas_total"]
        total_horas_ordinarias += d["horas_ordinarias"]
        total_horas_extra += d["horas_extra"]
        horas_extra_diurnas += d.get("horas_extra_diurnas", 0)
        horas_extra_nocturnas += d.get("horas_extra_nocturnas", 0)
        total_diurnas += d["horas_diurnas"]
        total_nocturnas += d["horas_nocturnas"]
        dias_laborados += 1
        if d["tipo_dia"] == "dominical":
            dias_dominicales += 1
            horas_dominicales += d["horas_total"]
        elif d["tipo_dia"] == "festivo":
            dias_festivos += 1
            horas_dominicales += d["horas_total"]

    auxilio_devengado = round(auxilio / 2) if (tiene_auxilio and auxilio and dias_laborados > 0) else 0
    total_devengado = round(total_bruto + auxilio_devengado)
    salario_quincena = int(salario / 2 + 0.5) if dias_laborados > 0 else 0
    base_cotizable = round(total_bruto)
    total_recargo_nocturno = sum(d.get("pago_recargo_nocturno", 0) for d in dias)
    total_recargo_dominical = sum(d.get("pago_recargo_dominical", 0) for d in dias)
    total_pago_extras = sum(d.get("pago_horas_extras", 0) for d in dias)
    deduccion_salud = round(base_cotizable * porc_salud)
    deduccion_pension = round(base_cotizable * porc_pension)
    total_deducciones = deduccion_salud + deduccion_pension
    total_neto = total_devengado - total_deducciones

    return {
        "dias_laborados": dias_laborados,
        "total_horas": round(total_horas, 2),
        "horas_ordinarias": round(total_horas_ordinarias, 2),
        "horas_extra": round(total_horas_extra, 2),
        "horas_extra_diurnas": round(horas_extra_diurnas, 2),
        "horas_extra_nocturnas": round(horas_extra_nocturnas, 2),
        "horas_diurnas": round(total_diurnas, 2),
        "horas_nocturnas": round(total_nocturnas, 2),
        "dias_dominicales": dias_dominicales,
        "dias_festivos": dias_festivos,
        "horas_dominicales": round(horas_dominicales, 2),
        "salario_base": salario,
        "salario_fijo": salario_quincena,
        "auxilio_transporte": auxilio_devengado,
        "base_cotizable": base_cotizable,
        "pago_recargos_nocturnos": round(total_recargo_nocturno),
        "pago_recargos_dominicales": round(total_recargo_dominical),
        "pago_horas_extras": round(total_pago_extras),
        "total_devengado": total_devengado,
        "deduccion_salud": deduccion_salud,
        "deduccion_pension": deduccion_pension,
        "total_deducciones": total_deducciones,
        "porc_salud": porc_salud,
        "porc_pension": porc_pension,
        "total_bruto": round(total_bruto, 0),
        "total_neto": total_neto,
        "detalle_dias": dias,
    }


def calcular_quincenas(employee_id: str, year: int, month: int,
                       salario: float = None, tiene_auxilio: bool = True,
                       pais_config=None) -> dict:
    resumen = calcular_mes(employee_id, year, month, salario, tiene_auxilio, pais_config)
    dias = resumen["detalle_dias"]
    salario = resumen["salario_base"]
    porc_salud = resumen["porc_salud"]
    porc_pension = resumen["porc_pension"]
    auxilio = resumen.get("auxilio_mensual", resumen["auxilio_transporte"])
    tiene_auxilio = auxilio > 0

    dias_q1 = [d for d in dias if int(d["fecha"].split("-")[2]) <= 15]
    dias_q2 = [d for d in dias if int(d["fecha"].split("-")[2]) > 15]

    ultimo_dia = calendar.monthrange(year, month)[1]
    q1_inicio = f"{year}-{month:02d}-01"
    q1_fin = f"{year}-{month:02d}-15"
    q2_inicio = f"{year}-{month:02d}-16"
    q2_fin = f"{year}-{month:02d}-{ultimo_dia:02d}"

    return {
        "employee_id": employee_id,
        "periodo": f"{year}-{month:02d}",
        "quincenas": [
            {
                "numero": 1,
                "label": "Quincena 1",
                "rango": f"{q1_inicio} al {q1_fin}",
                "dias_del_mes": f"1–15",
                **_resumir_periodo(dias_q1, salario, auxilio, tiene_auxilio, porc_salud, porc_pension),
            },
            {
                "numero": 2,
                "label": "Quincena 2",
                "rango": f"{q2_inicio} al {q2_fin}",
                "dias_del_mes": f"16–{ultimo_dia}",
                **_resumir_periodo(dias_q2, salario, auxilio, tiene_auxilio, porc_salud, porc_pension),
            },
        ],
    }