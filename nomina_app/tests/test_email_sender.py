from unittest.mock import patch, MagicMock


class TestEmailSender:
    def test_smtp_no_configurado(self, test_data_dir, monkeypatch):
        monkeypatch.setattr("modules.email_sender.DATA_DIR", test_data_dir)

        def mock_cargar_smtp():
            return {}
        monkeypatch.setattr("modules.email_sender._cargar_smtp_config", mock_cargar_smtp)

        from modules.email_sender import enviar_pdf_nomina
        res = enviar_pdf_nomina({"nombre": "Test"}, "2026-06", b"pdf_data")
        assert not res["ok"]
        assert "SMTP no configurado" in res["error"]

    def test_empleado_sin_correo(self, test_data_dir, monkeypatch):
        monkeypatch.setattr("modules.email_sender.DATA_DIR", test_data_dir)

        def mock_cargar_smtp():
            return {"host": "smtp.test.com", "user": "test@test.com"}
        monkeypatch.setattr("modules.email_sender._cargar_smtp_config", mock_cargar_smtp)

        from modules.email_sender import enviar_pdf_nomina
        res = enviar_pdf_nomina({"nombre": "Sin Correo"}, "2026-06", b"pdf_data")
        assert not res["ok"]
        assert "no tiene correo" in res["error"]

    def test_envio_exitoso(self, test_data_dir, monkeypatch):
        monkeypatch.setattr("modules.email_sender.DATA_DIR", test_data_dir)

        def mock_cargar_smtp():
            return {"host": "smtp.test.com", "port": 587,
                    "user": "user@test.com", "password": "pass",
                    "from_addr": "from@test.com"}
        monkeypatch.setattr("modules.email_sender._cargar_smtp_config", mock_cargar_smtp)

        mock_smtp = MagicMock()
        mock_smtp.__enter__.return_value = mock_smtp
        with patch("smtplib.SMTP", return_value=mock_smtp):
            from modules.email_sender import enviar_pdf_nomina
            res = enviar_pdf_nomina(
                {"nombre": "Test", "correo": "test@example.com", "id": "t1"},
                "2026-06", b"pdf_data",
            )
            assert res["ok"]
            mock_smtp.starttls.assert_called_once()
            mock_smtp.login.assert_called_once_with("user@test.com", "pass")
            mock_smtp.sendmail.assert_called_once()

    def test_envio_con_from_default(self, test_data_dir, monkeypatch):
        monkeypatch.setattr("modules.email_sender.DATA_DIR", test_data_dir)

        def mock_cargar_smtp():
            return {"host": "smtp.test.com", "port": 587,
                    "user": "user@test.com", "password": "pass",
                    "from_addr": ""}
        monkeypatch.setattr("modules.email_sender._cargar_smtp_config", mock_cargar_smtp)

        mock_smtp = MagicMock()
        mock_smtp.__enter__.return_value = mock_smtp
        with patch("smtplib.SMTP", return_value=mock_smtp):
            from modules.email_sender import enviar_pdf_nomina
            res = enviar_pdf_nomina(
                {"nombre": "Test", "correo": "test@example.com", "id": "t1"},
                "2026-06", b"pdf_data",
            )
            assert res["ok"]
