# NóminaApp

Aplicación web en **Python/Flask** para registrar jornadas laborales y calcular nómina, recargos, horas extra, prestaciones y liquidaciones, con legislación colombiana y configuración multi-país (CO, MX, AR, VE).

> Los cálculos son orientativos. Compara siempre los resultados contra el desprendible oficial y la normativa vigente.

## Características

- Registro de jornadas por bloques de trabajo y descansos.
- Detección automática de domingos y festivos colombianos (Ley Emiliani + Pascua).
- Cálculo de recargos nocturnos, dominicales/festivos y horas extra.
- Dashboards mensuales con KPIs y gráficos (Chart.js).
- Exportación de nómina a PDF (ReportLab) y CSV.
- Módulo de liquidación laboral: prima, cesantías, intereses, vacaciones e indemnización.
- Simulador de retiro y generación de cartas laborales.
- Importación de horarios desde mensajes de WhatsApp.
- Seguimiento de propinas.
- Gestión multi-empleado y vista de equipo.
- Autenticación con roles (`admin`, `empresario`, `empleado`) y protección CSRF.
- Persistencia local en archivos JSON, sin base de datos externa.

## Stack

| Capa | Tecnología |
|---|---|
| Backend | Python 3.11+, Flask 3, Flask-Login |
| Plantillas | Jinja2 |
| Frontend | HTML, CSS propio, JavaScript vanilla, Chart.js |
| PDF | ReportLab |
| Pruebas | pytest |
| Datos | JSON local en `nomina_app/data/` |

## Estructura

```text
Calculador_Nomina/
├── README.md
├── LICENSE
└── nomina_app/
    ├── app.py                 # Entrada Flask
    ├── requirements.txt       # Dependencias de la aplicación
    ├── requirements-dev.txt   # Dependencias de desarrollo y pruebas
    ├── config.py              # Constantes y configuración legal
    ├── modules/               # Lógica de negocio (cálculos, PDF, WhatsApp, etc.)
    ├── routes/                # Blueprints Flask
    ├── templates/             # Vistas Jinja2
    ├── static/                # CSS y JavaScript
    ├── utils/                 # Autenticación, almacenamiento y validadores
    ├── data/                  # Configuración de países y plantillas públicas
    └── tests/                 # Pruebas unitarias y de seguridad
```

Los datos privados (`data/auth`, `data/config`, `data/employees`, `data/jornadas`, `data/propinas`) no se versionan.

## Instalación y ejecución

Requisitos: Python 3.11+.

```powershell
cd nomina_app
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Abre `http://127.0.0.1:5000`.

En el primer arranque, si no existe ningún usuario, la app crea un administrador. Define `ADMIN_PASSWORD` en `.env`; si lo dejas vacío se genera una contraseña aleatoria y se imprime una sola vez en la consola.

## Variables de entorno

Copia `nomina_app/.env.example` como `nomina_app/.env` y completa los valores:

| Variable | Uso |
|---|---|
| `SECRET_KEY` | Clave de sesiones y CSRF |
| `ADMIN_PASSWORD` | Contraseña inicial del usuario administrador |
| `NOMINA_SMTP_HOST` | Servidor SMTP para envío de correos |
| `NOMINA_SMTP_PORT` | Puerto SMTP (por defecto 587) |
| `NOMINA_SMTP_USER` | Usuario SMTP |
| `NOMINA_SMTP_PASSWORD` | Contraseña o contraseña de aplicación SMTP |
| `NOMINA_SMTP_FROM` | Remitente de los correos |

## Pruebas

```powershell
cd nomina_app
pip install -r requirements-dev.txt
py -3.11 -m pytest
```

## Licencia

MIT. Consulta [LICENSE](LICENSE).
