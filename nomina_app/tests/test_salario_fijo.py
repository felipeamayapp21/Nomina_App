import json
from pathlib import Path

import pytest

from modules.calculos import calcular_mes, calcular_quincenas

EMPLOYEE_ID = "test-employee"


@pytest.fixture
def septiembre_2026(test_data_dir):
    """Seed 13 worked days in the second half of September 2026."""
    data = {
        f"2026-09-{dia:02d}": {
            "fecha": f"2026-09-{dia:02d}",
            "bloques": [
                {"inicio": "08:00", "fin": "12:00"},
                {"inicio": "13:00", "fin": "17:00"},
            ],
            "observaciones": "",
        }
        for dia in range(16, 29)
    }
    path = Path(test_data_dir) / "jornadas" / EMPLOYEE_ID / "2026-09.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return test_data_dir


def test_salario_fijo_reemplaza_pago_por_horas(app):
    res = calcular_mes(EMPLOYEE_ID, 2026, 6)

    assert res["dias_laborados"] == 2
    assert res["salario_fijo"] == 875453
    assert res["total_bruto"] == 875453
    assert res["pago_recargos_nocturnos"] == 0
    assert res["pago_recargos_dominicales"] == 0
    assert res["pago_horas_extras"] == 0
    assert res["auxilio_transporte"] == 124548
    assert res["base_cotizable"] == 875453
    assert res["deduccion_salud"] == 35018
    assert res["deduccion_pension"] == 35018
    assert res["total_devengado"] == 1000001
    assert res["total_neto"] == 929965

    assert sum(d["pago_salario"] for d in res["detalle_dias"]) == 875453
    assert sum(d["pago_bruto"] for d in res["detalle_dias"]) == res["total_bruto"]


def test_desglose_componentes_suma_al_bruto(app, septiembre_2026):
    res = calcular_mes(EMPLOYEE_ID, 2026, 9)

    assert res["salario_fijo"] == 875453
    assert res["base_cotizable"] == res["total_bruto"]
    assert res["total_bruto"] == (res["salario_fijo"] + res["pago_recargos_nocturnos"]
                                  + res["pago_recargos_dominicales"] + res["pago_horas_extras"])
    assert res["total_devengado"] == round(res["total_bruto"] + res["auxilio_transporte"])
    assert res["total_neto"] == res["total_devengado"] - res["total_deducciones"]
    assert sum(d["pago_salario"] for d in res["detalle_dias"]) == res["salario_fijo"]


def test_quincena_sin_dias_no_cobra_salario_ni_auxilio(app, septiembre_2026):
    qs = calcular_quincenas(EMPLOYEE_ID, 2026, 9)["quincenas"]

    assert qs[0]["dias_laborados"] == 0
    assert qs[0]["salario_fijo"] == 0
    assert qs[0]["total_bruto"] == 0
    assert qs[0]["auxilio_transporte"] == 0

    assert qs[1]["dias_laborados"] == 13
    assert qs[1]["salario_fijo"] == 875453
    assert qs[1]["base_cotizable"] == qs[1]["total_bruto"]
    assert qs[1]["auxilio_transporte"] == 124548
    assert qs[1]["total_devengado"] == qs[1]["total_bruto"] + qs[1]["auxilio_transporte"]
    assert qs[1]["total_devengado"] == resumen_devengado_mes(EMPLOYEE_ID)


def resumen_devengado_mes(employee_id):
    return calcular_mes(employee_id, 2026, 9)["total_devengado"]
