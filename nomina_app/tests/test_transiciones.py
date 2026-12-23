from datetime import date
from modules.calculos import valor_hora, recargo_dominical_festivo


class TestTransicionDivisor:
    def test_antes_15_jul_2026_divisor_220(self):
        vh = valor_hora(1_750_905, date(2026, 7, 14))
        assert vh == 1_750_905 / 220

    def test_desde_15_jul_2026_divisor_210(self):
        vh = valor_hora(1_750_905, date(2026, 7, 15))
        assert vh == 1_750_905 / 210

    def test_aumento_porcentual(self):
        antes = valor_hora(1_750_905, date(2026, 7, 14))
        despues = valor_hora(1_750_905, date(2026, 7, 15))
        # 220 -> 210 is ~4.76% increase
        assert despues > antes
        assert round(despues / antes, 4) == round(220 / 210, 4)

    def test_enero_2027_sigue_210(self):
        vh = valor_hora(1_750_905, date(2027, 1, 15))
        assert vh == 1_750_905 / 210


class TestTransicionDominical:
    def test_antes_1_jul_2026_recargo_80(self):
        assert recargo_dominical_festivo(date(2026, 6, 30)) == 0.80

    def test_15_jul_2026_recargo_90(self):
        assert recargo_dominical_festivo(date(2026, 7, 15)) == 0.90

    def test_entre_jul_2026_y_jul_2027_sigue_90(self):
        assert recargo_dominical_festivo(date(2027, 1, 15)) == 0.90

    def test_15_jul_2027_recargo_100(self):
        assert recargo_dominical_festivo(date(2027, 7, 15)) == 1.00

    def test_posterior_2027_recargo_100(self):
        assert recargo_dominical_festivo(date(2028, 1, 1)) == 1.00


class TestInteraccionDivisorYDominical:
    def test_valor_hora_y_recargo_en_transicion(self):
        vh_junio = valor_hora(1_750_905, date(2026, 6, 7))
        rec_junio = recargo_dominical_festivo(date(2026, 6, 7))
        assert vh_junio == 1_750_905 / 220
        assert rec_junio == 0.80

        vh_julio = valor_hora(1_750_905, date(2026, 7, 19))
        rec_julio = recargo_dominical_festivo(date(2026, 7, 19))
        assert vh_julio == 1_750_905 / 210
        assert rec_julio == 0.90

    def test_aumento_total_por_hora_dominical(self):
        # Hourly cost on a Sunday: before vs after July 15
        vh_antes = valor_hora(1_750_905, date(2026, 7, 12))
        rec_antes = recargo_dominical_festivo(date(2026, 7, 12))
        cost_antes = vh_antes * (1 + rec_antes)

        vh_despues = valor_hora(1_750_905, date(2026, 7, 19))
        rec_despues = recargo_dominical_festivo(date(2026, 7, 19))
        cost_despues = vh_despues * (1 + rec_despues)

        assert cost_despues > cost_antes
