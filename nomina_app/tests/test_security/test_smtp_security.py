import json
import os


class TestSmtpSecurity:
    def test_smtp_password_no_expuesta_en_parametros(self, client, test_data_dir):
        """Verify SMTP password is stored in JSON but not in HTML response."""
        client.post("/config/parametros", data={
            "smlmv": "1750905", "auxilio_transporte": "249095",
            "divisor_horas_antes_julio": "220",
            "divisor_horas_desde_julio": "210",
            "fecha_cambio_jornada": "2026-07-15", "hora_inicio_nocturno": "19",
            "recargo_nocturno": "0.35", "recargo_dominical": "0.9",
            "hora_extra_diurna": "0.25", "hora_extra_nocturna": "0.75",
            "umbral_horas_extra_dia": "8", "deduccion_salud": "4",
            "deduccion_pension": "4",
            "smtp_host": "smtp.gmail.com", "smtp_port": "587",
            "smtp_user": "user@gmail.com",
            "smtp_password": "super-secret-pass",
            "smtp_from": "from@gmail.com",
        })
        resp = client.get("/config/parametros")
        html = resp.data.decode()
        assert "super-secret-pass" not in html
        # Verify it IS stored in JSON
        params = json.load(open(
            os.path.join(test_data_dir, "config", "parametros.json"), encoding="utf-8"
        ))
        assert params["smtp_password"] == "super-secret-pass"

    def test_smtp_password_vacio_conserva_anterior(self, client, test_data_dir):
        """Submitting empty password should keep the existing one."""
        client.post("/config/parametros", data={
            "smlmv": "1750905", "auxilio_transporte": "249095",
            "divisor_horas_antes_julio": "220",
            "divisor_horas_desde_julio": "210",
            "fecha_cambio_jornada": "2026-07-15", "hora_inicio_nocturno": "19",
            "recargo_nocturno": "0.35", "recargo_dominical": "0.9",
            "hora_extra_diurna": "0.25", "hora_extra_nocturna": "0.75",
            "umbral_horas_extra_dia": "8", "deduccion_salud": "4",
            "deduccion_pension": "4",
            "smtp_host": "smtp.gmail.com", "smtp_port": "587",
            "smtp_user": "user@gmail.com",
            "smtp_password": "existing-pass",
            "smtp_from": "from@gmail.com",
        })
        client.post("/config/parametros", data={
            "smlmv": "1750905", "auxilio_transporte": "249095",
            "divisor_horas_antes_julio": "220",
            "divisor_horas_desde_julio": "210",
            "fecha_cambio_jornada": "2026-07-15", "hora_inicio_nocturno": "19",
            "recargo_nocturno": "0.35", "recargo_dominical": "0.9",
            "hora_extra_diurna": "0.25", "hora_extra_nocturna": "0.75",
            "umbral_horas_extra_dia": "8", "deduccion_salud": "4",
            "deduccion_pension": "4",
            "smtp_host": "", "smtp_port": "587",
            "smtp_user": "", "smtp_password": "",
            "smtp_from": "",
        })
        params = json.load(open(
            os.path.join(test_data_dir, "config", "parametros.json"), encoding="utf-8"
        ))
        assert params["smtp_password"] == "existing-pass"

    def test_smtp_password_nuevo_reemplaza_anterior(self, client, test_data_dir):
        """Submitting a non-empty password should replace the old one."""
        client.post("/config/parametros", data={
            "smlmv": "1750905", "auxilio_transporte": "249095",
            "divisor_horas_antes_julio": "220",
            "divisor_horas_desde_julio": "210",
            "fecha_cambio_jornada": "2026-07-15", "hora_inicio_nocturno": "19",
            "recargo_nocturno": "0.35", "recargo_dominical": "0.9",
            "hora_extra_diurna": "0.25", "hora_extra_nocturna": "0.75",
            "umbral_horas_extra_dia": "8", "deduccion_salud": "4",
            "deduccion_pension": "4",
            "smtp_host": "", "smtp_port": "587",
            "smtp_user": "", "smtp_password": "new-pass",
            "smtp_from": "",
        })
        params = json.load(open(
            os.path.join(test_data_dir, "config", "parametros.json"), encoding="utf-8"
        ))
        assert params["smtp_password"] == "new-pass"
