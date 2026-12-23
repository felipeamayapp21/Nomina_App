from datetime import date
from modules.calculos import calcular_dia


class TestOvertimeProportional:
    def test_8h_dia_normal_sin_extra(self):
        fecha = date(2026, 6, 1)
        bloques = [{"inicio": "08:00", "fin": "12:00"}, {"inicio": "13:00", "fin": "17:00"}]
        res = calcular_dia(fecha, bloques, 1_750_905, horas_ordinarias_dia=8)
        assert res["horas_extra"] == 0.0
        assert res["horas_ordinarias"] == 8.0

    def test_9h_con_ordinarias_8(self):
        fecha = date(2026, 6, 1)
        bloques = [{"inicio": "08:00", "fin": "12:00"}, {"inicio": "13:00", "fin": "18:00"}]
        res = calcular_dia(fecha, bloques, 1_750_905, horas_ordinarias_dia=8)
        assert res["horas_total"] == 9.0
        assert res["horas_extra"] == 1.0
        assert res["horas_ordinarias"] == 8.0

    def test_9h_con_ordinarias_9_sin_extra(self):
        fecha = date(2026, 6, 1)
        bloques = [{"inicio": "08:00", "fin": "12:00"}, {"inicio": "13:00", "fin": "18:00"}]
        res = calcular_dia(fecha, bloques, 1_750_905, horas_ordinarias_dia=9)
        assert res["horas_extra"] == 0.0
        assert res["horas_ordinarias"] == 9.0

    def test_11h_con_ordinarias_9(self):
        fecha = date(2026, 6, 1)
        bloques = [{"inicio": "08:00", "fin": "12:00"}, {"inicio": "13:00", "fin": "20:00"}]
        res = calcular_dia(fecha, bloques, 1_750_905, horas_ordinarias_dia=9)
        assert res["horas_total"] == 11.0
        assert res["horas_extra"] == 2.0
        assert res["horas_ordinarias"] == 9.0

    def test_extra_proporcional_diurna_nocturna(self):
        fecha = date(2026, 6, 1)
        # 12h: 18:00-06:00 -> 1h diurna (18-19) + 11h nocturna (19-06)
        bloques = [{"inicio": "18:00", "fin": "06:00"}]
        res = calcular_dia(fecha, bloques, 1_750_905, horas_ordinarias_dia=8)
        assert res["horas_total"] == 12.0
        assert res["horas_extra"] == 4.0
        assert res["horas_ordinarias"] == 8.0
        # Proportional split: 12h total, 1h diurna, 11h nocturna
        # extra_diurna = 4 * 1/12 ≈ 0.33, extra_nocturna = 4 * 11/12 ≈ 3.67
        extra_diurna = round(4 * 1 / 12, 2)
        extra_nocturna = round(4 - extra_diurna, 2)
        assert res["horas_extra"] == extra_diurna + extra_nocturna

    def test_extra_proporcional_diurna_nocturna_dominical(self):
        # Sunday June 7, 2026
        fecha = date(2026, 6, 7)
        bloques = [{"inicio": "08:00", "fin": "12:00"}, {"inicio": "13:00", "fin": "18:00"}]
        res = calcular_dia(fecha, bloques, 1_750_905, horas_ordinarias_dia=8)
        assert res["tipo_dia"] == "dominical"
        assert res["horas_total"] == 9.0
        assert res["horas_extra"] == 1.0
        assert res["pago_bruto"] > 0

    def test_extras_cronologicas_son_las_ultimas_horas(self):
        # 9h diurnas (08-17) + 3h nocturnas (19-22), umbral 7
        # -> ordinarias: 7h diurnas; extras: 2h diurnas + 3h nocturnas
        fecha = date(2026, 7, 2)
        bloques = [{"inicio": "19:00", "fin": "22:00"}, {"inicio": "08:00", "fin": "17:00"}]
        res = calcular_dia(fecha, bloques, 1_750_905, horas_ordinarias_dia=7)
        assert res["horas_total"] == 12.0
        assert res["horas_extra_diurnas"] == 2.0
        assert res["horas_extra_nocturnas"] == 3.0
        assert res["horas_ordinarias"] == 7.0
        assert round(res["horas_ordinarias"] + res["horas_extra"], 2) == res["horas_total"]
