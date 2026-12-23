from datetime import time

from modules.whatsapp_parser import extraer_turnos, parsear_bloque, parsear_hora


class TestParsearHora:
    def test_hora_simple_tarde(self):
        assert parsear_hora("4") == time(16, 0)
        assert parsear_hora("11") == time(11, 0)
        assert parsear_hora("12") == time(12, 0)
        assert parsear_hora("9") == time(9, 0)
        assert parsear_hora("18") == time(18, 0)

    def test_hora_con_minutos_tarde(self):
        assert parsear_hora("3:30") == time(15, 30)
        assert parsear_hora("1:05") == time(13, 5)
        assert parsear_hora("10:30") == time(10, 30)
        assert parsear_hora("9:30") == time(9, 30)
        assert parsear_hora("12:30") == time(12, 30)

    def test_hora_sin_separador(self):
        assert parsear_hora("1030") == time(10, 30)
        assert parsear_hora("330") == time(15, 30)


class TestParsearBloque:
    def test_jornada_normal(self):
        assert parsear_bloque("8-12/13-17") == [
            (time(8, 0), time(12, 0)),
            (time(13, 0), time(17, 0)),
        ]

    def test_fin_de_tarde_en_madrugada_no(self):
        assert parsear_bloque("4-11") == [(time(16, 0), time(23, 0))]

    def test_inicio_con_minutos_tarde(self):
        assert parsear_bloque("3:30-10") == [(time(15, 30), time(22, 0))]

    def test_dos_bloques_tarde_y_noche(self):
        assert parsear_bloque("10:30-3:30/7-10") == [
            (time(10, 30), time(15, 30)),
            (time(19, 0), time(22, 0)),
        ]

    def test_segundo_bloque_pasa_a_tarde(self):
        assert parsear_bloque("11-4/7-9:30") == [
            (time(11, 0), time(16, 0)),
            (time(19, 0), time(21, 30)),
        ]

    def test_segundo_bloque_hasta_1030(self):
        assert parsear_bloque("11-4/7-10:30") == [
            (time(11, 0), time(16, 0)),
            (time(19, 0), time(22, 30)),
        ]

    def test_mediodia_y_noche(self):
        assert parsear_bloque("12-3/6-10") == [
            (time(12, 0), time(15, 0)),
            (time(18, 0), time(22, 0)),
        ]

    def test_texto_extra_al_final(self):
        assert parsear_bloque("12:30-2/5-10 Nota") == [
            (time(12, 30), time(14, 0)),
            (time(17, 0), time(22, 0)),
        ]

    def test_jornada_completa_unica(self):
        assert parsear_bloque("9-18") == [(time(9, 0), time(18, 0))]
        assert parsear_bloque("11-4") == [(time(11, 0), time(16, 0))]
        assert parsear_bloque("12:30-2") == [(time(12, 30), time(14, 0))]
        assert parsear_bloque("5-10") == [(time(17, 0), time(22, 0))]

    def test_turno_nocturno_se_conserva(self):
        assert parsear_bloque("22-6") == [(time(22, 0), time(6, 0))]


MENSAJE_EJEMPLO = """MIÉRCOLES 16-09-26
@<Empleado_Prueba/>
3:30-10

JUEVES 17-09-26
@<Empleado_Prueba/>
10:30-3:30/7-10

VIERNES 18-09-26
@<Empleado_Prueba/>
4-11

SÁBADO 19-09-26
@<Empleado_Prueba/>
11-4/7-9:30

DOMINGO 20-09-26
@<Empleado_Prueba/>
11-4/7-9:30

LUNES 21-09-26
@<Empleado_Prueba/>
12:30-2/5-10 Nota

MARTES 22-09-26
@<Empleado_Prueba/>
Descansa

MIÉRCOLES 23-09-26
@<Empleado_Prueba/>
11-4/7-9:30

JUEVES 24-09-26
@<Empleado_Prueba/>
11-4/7-9:30

VIERNES 25-09-26
@<Empleado_Prueba/>
12-3/6-10

SÁBADO 26-09-26
@<Empleado_Prueba/>
11-4/7-10:30

DOMINGO 27-09-26
@<Empleado_Prueba/>
11-4/7-10:30

LUNES 28-09-26
@<Empleado_Prueba/>
12:30-2/5-11 Nota

MARTES 29-09-26
@<Empleado_Prueba/>
Descansa

MIÉRCOLES 30-09-26
@<Empleado_Prueba/>
11-4/7-10
"""


class TestExtraerTurnos:
    def test_mensaje_completo(self):
        turnos = extraer_turnos(MENSAJE_EJEMPLO, "Empleado_Prueba")
        assert [t["fecha"] for t in turnos] == [
            "2026-09-16", "2026-09-17", "2026-09-18", "2026-09-19",
            "2026-09-20", "2026-09-21", "2026-09-23", "2026-09-24",
            "2026-09-25", "2026-09-26", "2026-09-27", "2026-09-28",
            "2026-09-30",
        ]

    def test_ningun_bloque_queda_invertido(self):
        turnos = extraer_turnos(MENSAJE_EJEMPLO, "Empleado_Prueba")
        for t in turnos:
            for b in t["bloques"]:
                assert b["inicio"] < b["fin"], (t["fecha"], b)

    def test_horarios_del_mensaje(self):
        turnos = {t["fecha"]: t["bloques"] for t in
                  extraer_turnos(MENSAJE_EJEMPLO, "Empleado_Prueba")}
        assert turnos["2026-09-16"] == [
            {"inicio": "15:30", "fin": "22:00"}]
        assert turnos["2026-09-17"] == [
            {"inicio": "10:30", "fin": "15:30"},
            {"inicio": "19:00", "fin": "22:00"},
        ]
        assert turnos["2026-09-18"] == [
            {"inicio": "16:00", "fin": "23:00"}]
        assert turnos["2026-09-19"] == [
            {"inicio": "11:00", "fin": "16:00"},
            {"inicio": "19:00", "fin": "21:30"},
        ]
        assert turnos["2026-09-21"] == [
            {"inicio": "12:30", "fin": "14:00"},
            {"inicio": "17:00", "fin": "22:00"},
        ]
        assert turnos["2026-09-28"] == [
            {"inicio": "12:30", "fin": "14:00"},
            {"inicio": "17:00", "fin": "23:00"},
        ]

    def test_dias_de_descanso_no_generan_turno(self):
        turnos = extraer_turnos(MENSAJE_EJEMPLO, "Empleado_Prueba")
        assert "2026-09-22" not in [t["fecha"] for t in turnos]
        assert "2026-09-29" not in [t["fecha"] for t in turnos]

    def test_nombre_en_linea_diferente(self):
        msg = "*lun 01-06-26*\n@Juan Perez\n8-12"
        turnos = extraer_turnos(msg, "Juan Perez")
        assert turnos == [{
            "fecha": "2026-06-01",
            "bloques": [{"inicio": "08:00", "fin": "12:00"}],
        }]

    def test_fecha_y_horas_en_la_misma_linea(self):
        turnos = extraer_turnos("lun 09-11-26 8-12/13-17", "F")
        assert turnos == [{
            "fecha": "2026-11-09",
            "bloques": [{"inicio": "08:00", "fin": "12:00"},
                        {"inicio": "13:00", "fin": "17:00"}],
        }]

    def test_fecha_con_asteriscos_y_horas_en_la_misma_linea(self):
        turnos = extraer_turnos("*mar 10-11-26* 13-17", "F")
        assert turnos == [{
            "fecha": "2026-11-10",
            "bloques": [{"inicio": "13:00", "fin": "17:00"}],
        }]

    def test_dias_sin_cero_delante(self):
        turnos = extraer_turnos("lun 9-11-26\n8-12", "F")
        assert turnos == [{
            "fecha": "2026-11-09",
            "bloques": [{"inicio": "08:00", "fin": "12:00"}],
        }]

    def test_varios_dias_con_horas_en_su_linea(self):
        msg = "lun 09-11-26 8-12\nmar 10-11-26 13-17\nmié 11-11-26\n9-18"
        turnos = extraer_turnos(msg, "F")
        assert [t["fecha"] for t in turnos] == [
            "2026-11-09", "2026-11-10", "2026-11-11"]

    def test_linea_de_horas_sin_fecha_previa_se_ignora(self):
        assert extraer_turnos("8-12/13-17", "F") == []
