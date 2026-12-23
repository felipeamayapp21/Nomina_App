from datetime import date

from modules.calculos import calcular_mes
from modules.festivos import es_dominical_por_decreto


EMPLOYEE_ID = "test-employee"
YEAR = 2026
MONTH = 6
NOMBRE_EMPLEADO = "Test Employee"


def _fmt_money(v):
    return f"${v:,.0f}".replace(",", ".")


def _weekday_es(d):
    return ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"][d.weekday()]


def _razon_dominical(fecha, dia_descanso, tipo_dia=None):
    # FIX: un día "festivo" real (ej. 13/jul/2026, Ley 2578) no debe
    # pasar por la lógica de domingo/decreto/contrato — esa lógica es
    # solo para "dominical". Se identifica aparte.
    if tipo_dia == "festivo":
        return "FESTIVO"
    if es_dominical_por_decreto(fecha):
        return "DECRETO PETRO"
    if fecha.weekday() == 6:
        return "domingo"
    if fecha.weekday() == dia_descanso:
        return f"contrato ({_weekday_es(fecha)})"
    return ""


class TestDashboardCompleto:
    def test_resumen_mensual(self, app, capsys):
        res = calcular_mes(EMPLOYEE_ID, YEAR, MONTH)

        print("\n")
        print("=" * 72)
        print(f"  DASHBOARD MENSUAL - {NOMBRE_EMPLEADO}")
        print(f"  Periodo: {res['periodo']}")
        print("=" * 72)

        print("\n  KPIs DEL DASHBOARD")
        print("  " + "-" * 60)
        kpis = [
            ("Salario base", _fmt_money(res["salario_base"])),
            ("Auxilio transporte", _fmt_money(res["auxilio_transporte"])),
            ("", ""),
            ("Dias laborados", str(res["dias_laborados"])),
            ("Dias dominicales", str(res["dias_dominicales"])),
            ("Dias festivos", str(res["dias_festivos"])),
            ("", ""),
            ("Horas totales", f"{res['total_horas']}h"),
            ("Horas ordinarias", f"{res['horas_ordinarias']}h"),
            ("Horas extra", f"{res['horas_extra']}h"),
            ("Horas dominicales", f"{res['horas_dominicales']}h"),
            ("Horas nocturnas", f"{res['horas_nocturnas']}h"),
            ("Horas diurnas (normales)", f"{res['horas_normales_diurnas']}h"),
            ("Horas nocturnas (normales)", f"{res['horas_normales_nocturnas']}h"),
            ("", ""),
            ("Total bruto", _fmt_money(res["total_bruto"])),
            ("Deduccion salud (4%)", _fmt_money(res["deduccion_salud"])),
            ("Deduccion pension (4%)", _fmt_money(res["deduccion_pension"])),
            ("Total deducciones", _fmt_money(res["total_deducciones"])),
            ("", ""),
            ("DEVENGADO", _fmt_money(res["total_devengado"])),
            ("NETO A PAGAR", _fmt_money(res["total_neto"])),
        ]
        for label, val in kpis:
            if not label:
                print()
            else:
                print(f"  {label:<30} {val:>30}")

        print("\n\n  DETALLE POR DIA (turnos y tipo)")
        print("  " + "-" * 68)
        header = "  {:<12} {:<11} {:<32} {:>5} {:>5} {:>5} {:>12}".format(
            "Fecha", "Tipo", "Turnos", "H.Dur", "H.Noc", "Extra", "Pago"
        )
        print(header)
        print("  " + "-" * 68)

        empleado_emp = {
            "id": EMPLOYEE_ID,
            "salario_base": 1750905,
            "tiene_auxilio_transporte": True,
            "horas_ordinarias_dia": 8,
            "dias_semana": 6,
            "dia_descanso": 1,
        }

        dominicales_total = 0.0
        normales_total = 0.0

        for d in res["detalle_dias"]:
            fecha_obj = date.fromisoformat(d["fecha"])

            turnos_str = ", ".join(
                f"{b['inicio']}-{b['fin']}" for b in d["bloques"]
            )

            tipo = d["tipo_dia"].upper()
            marker = ""
            if d["tipo_dia"] == "dominical":
                razon = _razon_dominical(fecha_obj, empleado_emp["dia_descanso"], d["tipo_dia"])
                tipo_str = f"{tipo}*"
                marker = f" <- {razon}"
                dominicales_total += d["pago_bruto"]
            elif d["tipo_dia"] == "festivo":
                tipo_str = f"{tipo}*"
                marker = " <- FESTIVO"
                dominicales_total += d["pago_bruto"]
            else:
                tipo_str = tipo
                normales_total += d["pago_bruto"]

            print(
                f"  {d['fecha']:<12} {tipo_str:<11} {turnos_str:<32} "
                f"{d['horas_diurnas']:>5.1f} {d['horas_nocturnas']:>5.1f} "
                f"{d['horas_extra']:>5.1f} {_fmt_money(d['pago_bruto']):>12}"
            )
            if marker:
                print(f"  {'':12} {'':11} {marker}")

        print("  " + "-" * 68)
        print()

        print("  RESUMEN TIPO DE DIA")
        print("  " + "-" * 60)
        dominicales_desglose = {"domingo": 0, "decreto": 0, "contrato": 0, "festivo": 0}
        for d in res["detalle_dias"]:
            fecha_obj = date.fromisoformat(d["fecha"])
            if d["tipo_dia"] in ("dominical", "festivo"):
                razon = _razon_dominical(fecha_obj, empleado_emp["dia_descanso"], d["tipo_dia"])
                if razon == "FESTIVO":
                    dominicales_desglose["festivo"] += 1
                elif "DECRETO" in razon:
                    dominicales_desglose["decreto"] += 1
                elif "domingo" in razon:
                    dominicales_desglose["domingo"] += 1
                elif "contrato" in razon:
                    dominicales_desglose["contrato"] += 1

        print(f"  Dias dominicales total:  {res['dias_dominicales']}")
        print(f"    - Por domingo:         {dominicales_desglose['domingo']}")
        print(f"    - Por decreto Petro:   {dominicales_desglose['decreto']}")
        print(f"    - Por contrato:        {dominicales_desglose['contrato']}")
        print(f"  Dias festivos:           {res['dias_festivos']} (Ley 2578/2025, ley Emiliani: {dominicales_desglose['festivo']})")
        print(f"  Dias normales:           {res['dias_laborados'] - res['dias_dominicales'] - res['dias_festivos']}")
        print()
        print(f"  Total dominicales: {_fmt_money(dominicales_total)}")
        print(f"  Total normales:    {_fmt_money(normales_total)}")
        print()
        print("=" * 72)
        print(f"  NOTA: '*' = dia con recargo dominical/festivo")
        # FIX: la transición del recargo dominical/festivo es el 1 de
        # julio (Ley 2466/2025, art. 20), no el 15 -- esa fecha es la
        # del cambio de jornada (Ley 2101/2021, una norma distinta).
        print(f"  Recargo dominical: 80% (antes 1/Jul) -> 90% (desde 1/Jul)")
        print(f"  Divisor horas: 220 (antes 15/Jul) -> 210 (desde 15/Jul)")
        print("=" * 72)

        assert res["dias_laborados"] == 2
        assert res["total_horas"] == 16.0
        assert res["dias_dominicales"] == 0
        assert res["dias_festivos"] == 0
        assert res["total_neto"] > 0

        dominicales_dates = [
            d["fecha"] for d in res["detalle_dias"] if d["tipo_dia"] == "dominical"
        ]
        for df in dominicales_dates:
            assert date.fromisoformat(df).weekday() == 1 or es_dominical_por_decreto(date.fromisoformat(df))

        for d in res["detalle_dias"]:
            assert d["horas_total"] > 0
            assert d["pago_bruto"] > 0
            assert d["horas_diurnas"] + d["horas_nocturnas"] == d["horas_total"]

        assert res["total_devengado"] == round(res["total_bruto"] + res["auxilio_transporte"])
        assert res["total_deducciones"] == res["deduccion_salud"] + res["deduccion_pension"]
        assert res["total_neto"] == res["total_devengado"] - res["total_deducciones"]
