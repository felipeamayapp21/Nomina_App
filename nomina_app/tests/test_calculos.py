"""Tests para modules.calculos — importa directamente del módulo de producción."""
from datetime import date
from modules.calculos import (
    valor_hora,
    recargo_dominical_festivo,
    procesar_bloque,
    calcular_dia,
)


class TestValorHora:
    def test_220_antes_de_transicion(self):
        vh = valor_hora(1_750_905, date(2026, 7, 1), fecha_cambio=date(2026, 7, 15))
        assert round(vh, 2) == 7958.66

    def test_210_despues_de_transicion(self):
        vh = valor_hora(1_750_905, date(2026, 7, 20), fecha_cambio=date(2026, 7, 15))
        assert round(vh, 2) == 8337.64


class TestRecargoDominicalFestivo:
    def test_antes_julio_2025(self):
        assert recargo_dominical_festivo(date(2025, 6, 30)) == 0.80

    def test_90_desde_julio_2026(self):
        assert recargo_dominical_festivo(date(2026, 7, 1)) == 0.90

    def test_80_antes_julio_2026(self):
        assert recargo_dominical_festivo(date(2026, 1, 15)) == 0.80

    def test_100_desde_julio_2027(self):
        assert recargo_dominical_festivo(date(2027, 7, 1)) == 1.00


class TestProcesarBloque:
    def test_diurno_simple(self):
        r = procesar_bloque("08:00", "12:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 4.0
        assert r["horas_nocturnas"] == 0.0

    def test_nocturno_simple(self):
        r = procesar_bloque("19:00", "23:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 0.0
        assert r["horas_nocturnas"] == 4.0

    def test_mixto_diurno_nocturno(self):
        r = procesar_bloque("12:30", "23:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 6.5
        assert r["horas_nocturnas"] == 4.0

    def test_cruce_medianoche(self):
        r = procesar_bloque("22:00", "02:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 0.0
        assert r["horas_nocturnas"] == 4.0

    def test_madrugada_hasta_6am(self):
        r = procesar_bloque("02:00", "08:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 2.0
        assert r["horas_nocturnas"] == 4.0

    def test_turno_completo(self):
        r = procesar_bloque("12:30", "14:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 1.5
        assert r["horas_nocturnas"] == 0.0

    def test_cruce_6am_desde_noche(self):
        r = procesar_bloque("23:00", "07:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 1.0
        assert r["horas_nocturnas"] == 7.0

    def test_cruce_6am_desde_tarde(self):
        r = procesar_bloque("18:00", "08:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 3.0
        assert r["horas_nocturnas"] == 11.0

    def test_madrugada_cruce_6am(self):
        r = procesar_bloque("02:00", "09:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 3.0
        assert r["horas_nocturnas"] == 4.0

    def test_medianoche_a_manana(self):
        r = procesar_bloque("00:00", "08:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 2.0
        assert r["horas_nocturnas"] == 6.0

    def test_nocturno_a_medianoche(self):
        r = procesar_bloque("22:00", "00:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 0.0
        assert r["horas_nocturnas"] == 2.0

    def test_cierre_19_a_06(self):
        r = procesar_bloque("19:00", "06:00", 1_750_905, date(2026, 7, 2))
        assert r["horas_diurnas"] == 0.0
        assert r["horas_nocturnas"] == 11.0


class TestCalcularDia:
    def test_dia_normal_sin_extra(self):
        bloques = [{"inicio": "08:00", "fin": "17:00"}]
        r = calcular_dia(date(2026, 7, 2), bloques, 1_750_905, horas_ordinarias_dia=8)
        assert r["tipo_dia"] == "normal"
        assert r["horas_extra"] == 1.0

    def test_dia_normal_8h_exactas(self):
        bloques = [{"inicio": "08:00", "fin": "16:00"}]
        r = calcular_dia(date(2026, 7, 2), bloques, 1_750_905, horas_ordinarias_dia=8)
        assert r["horas_extra"] == 0.0
        assert r["pago_bruto"] > 0

    def test_pago_nocturno_mayor_que_diurno(self):
        diurno = calcular_dia(
            date(2026, 7, 2), [{"inicio": "06:00", "fin": "10:00"}], 1_750_905
        )
        nocturno = calcular_dia(
            date(2026, 7, 2), [{"inicio": "19:00", "fin": "23:00"}], 1_750_905
        )
        assert nocturno["pago_bruto"] > diurno["pago_bruto"]

    def test_extra_diurnas_y_nocturnas_se_dividen(self):
        bloques = [{"inicio": "08:00", "fin": "17:00"}, {"inicio": "19:00", "fin": "22:00"}]
        r = calcular_dia(date(2026, 7, 2), bloques, 1_750_905, horas_ordinarias_dia=7)
        assert r["horas_extra_diurnas"] > 0
        assert r["horas_extra_nocturnas"] > 0
        assert r["horas_extra"] == round(r["horas_extra_diurnas"] + r["horas_extra_nocturnas"], 2)
