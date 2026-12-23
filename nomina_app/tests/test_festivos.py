from datetime import date
from modules.festivos import calcular_pascua, trasladar_a_lunes, obtener_festivos, es_domingo_o_festivo


class TestCalcularPascua:
    def test_pascua_2025(self):
        assert calcular_pascua(2025) == date(2025, 4, 20)

    def test_pascua_2026(self):
        assert calcular_pascua(2026) == date(2026, 4, 5)

    def test_pascua_2027(self):
        assert calcular_pascua(2027) == date(2027, 3, 28)

    def test_pascua_2028(self):
        assert calcular_pascua(2028) == date(2028, 4, 16)


class TestTrasladarALunes:
    def test_domingo_se_mueve_a_lunes(self):
        domingo = date(2026, 7, 12)
        assert trasladar_a_lunes(domingo).weekday() == 0

    def test_lunes_se_queda(self):
        lunes = date(2026, 7, 13)
        assert trasladar_a_lunes(lunes) == lunes

    def test_martes_traslada_lunes_siguiente(self):
        martes = date(2026, 7, 14)
        result = trasladar_a_lunes(martes)
        assert result.weekday() == 0
        assert result == date(2026, 7, 20)

    def test_sabado_traslada_lunes_siguiente(self):
        sabado = date(2026, 7, 11)
        result = trasladar_a_lunes(sabado)
        assert result == date(2026, 7, 13)


class TestObtenerFestivos:
    def test_festivos_fijos_2026(self):
        f = obtener_festivos(2026)
        assert date(2026, 1, 1) in f
        assert date(2026, 5, 1) in f
        assert date(2026, 7, 20) in f
        assert date(2026, 8, 7) in f
        assert date(2026, 12, 8) in f
        assert date(2026, 12, 25) in f

    def test_pascua_y_derivados_2026(self):
        f = obtener_festivos(2026)
        pascua = date(2026, 4, 5)
        assert pascua in f
        assert date(2026, 4, 2) in f  # Jueves Santo
        assert date(2026, 4, 3) in f  # Viernes Santo

    def test_trasladables_2026(self):
        f = obtener_festivos(2026)
        # Reyes Magos (6 ene) -> lunes 12 ene 2026
        assert date(2026, 1, 12) in f
        # San Jose (19 mar) -> lunes 23 mar 2026
        assert date(2026, 3, 23) in f

    def test_festivos_no_duplicados(self):
        f2025 = obtener_festivos(2025)
        f2026 = obtener_festivos(2026)
        f2027 = obtener_festivos(2027)
        for fs in [f2025, f2026, f2027]:
            assert len(fs) == len(set(fs))

    def test_conteo_festivos_2026(self):
        f = obtener_festivos(2026)
        assert len(f) == 20


class TestEsDomingoOFestivo:
    def test_domingo(self):
        assert es_domingo_o_festivo(date(2026, 7, 12))

    def test_festivo_fijo(self):
        assert es_domingo_o_festivo(date(2026, 1, 1))

    def test_lunes_normal(self):
        assert not es_domingo_o_festivo(date(2026, 7, 6))

    def test_lunes_por_decreto(self):
        assert es_domingo_o_festivo(date(2026, 7, 13))

    def test_viernes_santo(self):
        assert es_domingo_o_festivo(date(2026, 4, 3))
