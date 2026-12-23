import json
import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders

logger = logging.getLogger(__name__)
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _cargar_smtp_config():
    path = os.path.join(DATA_DIR, "config", "parametros.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            params = json.load(f)
        return {
            "host": params.get("smtp_host", ""),
            "port": params.get("smtp_port", 587),
            "user": params.get("smtp_user", ""),
            "password": params.get("smtp_password", "") or os.environ.get("NOMINA_SMTP_PASSWORD", ""),
            "from_addr": params.get("smtp_from", ""),
        }
    return {}


def enviar_pdf_nomina(empleado: dict, periodo: str, pdf_bytes: bytes) -> dict:
    cfg = _cargar_smtp_config()
    if not cfg.get("host") or not cfg.get("user"):
        logger.error("SMTP: credenciales no configuradas")
        return {"ok": False, "error": "SMTP no configurado. Ve a Parámetros > Configuración SMTP."}

    to_addr = empleado.get("correo", "")
    if not to_addr or "@" not in to_addr:
        return {"ok": False, "error": f"El empleado {empleado.get('nombre', '')} no tiene correo válido."}

    msg = MIMEMultipart()
    msg["From"] = cfg["from_addr"] or cfg["user"]
    msg["To"] = to_addr
    msg["Subject"] = f"Nómina {periodo} — {empleado.get('nombre', '')}"

    cuerpo = f"""Hola,

Adjunto encontrarás el resumen de tu nómina correspondiente a {periodo}.

Generado por NóminaApp
"""
    msg.attach(MIMEText(cuerpo, "plain", "utf-8"))

    part = MIMEBase("application", "octet-stream")
    part.set_payload(pdf_bytes)
    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f'attachment; filename="nomina_{empleado.get("id", "empleado")}_{periodo}.pdf"',
    )
    msg.attach(part)

    try:
        with smtplib.SMTP(cfg["host"], cfg["port"], timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(cfg["user"], cfg["password"])
            server.sendmail(msg["From"], [to_addr], msg.as_string())
        logger.info(f"Correo enviado a {to_addr}")
        return {"ok": True}
    except smtplib.SMTPAuthenticationError:
        return {"ok": False, "error": "Error de autenticación SMTP. Si usas Gmail, crea una Contraseña de aplicación en myaccount.google.com Seguridad."}
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error: {e}")
        return {"ok": False, "error": f"Error al enviar: {str(e)}"}
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        return {"ok": False, "error": "Error inesperado. Revisa la consola."}


def enviar_correo_recuperacion(destinatario: str, link: str) -> dict:
    cfg = _cargar_smtp_config()
    if not cfg.get("host") or not cfg.get("user"):
        return {"ok": False, "error": "SMTP no configurado."}

    cuerpo_html = f"""
    <div style="font-family:Inter,sans-serif;max-width:480px;margin:auto;">
      <h2 style="color:#f0b429;">Recuperar contraseña</h2>
      <p>Recibimos una solicitud para restablecer la contraseña de tu cuenta
         en <strong>NóminaApp</strong>.</p>
      <a href="{link}" style="
         display:inline-block;
         background:#f0b429;
         color:#000;
         padding:12px 28px;
         border-radius:8px;
         font-weight:700;
         text-decoration:none;
         margin:1rem 0;">
        Restablecer contraseña
      </a>
      <p style="color:#888;font-size:0.85rem;">
        Este enlace expira en 30 minutos.<br>
        Si no solicitaste este cambio, ignora este correo.
      </p>
    </div>
    """

    msg = MIMEMultipart()
    msg["From"] = cfg["from_addr"] or cfg["user"]
    msg["To"] = destinatario
    msg["Subject"] = "Recuperar contraseña — NóminaApp"
    msg.attach(MIMEText(cuerpo_html, "html"))

    try:
        with smtplib.SMTP(cfg["host"], cfg["port"], timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(cfg["user"], cfg["password"])
            server.sendmail(msg["From"], [destinatario], msg.as_string())
        return {"ok": True}
    except smtplib.SMTPAuthenticationError:
        return {"ok": False, "error": "Error de autenticación SMTP."}
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error recuperacion: {e}")
        return {"ok": False, "error": str(e)}
    except Exception as e:
        logger.error(f"Error inesperado recuperacion: {e}")
        return {"ok": False, "error": "Error inesperado."}
