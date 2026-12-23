import io
import json
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer
)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "documentos")

_SLUGS_CATEGORIAS = [
    "documentos-que-deben-entregarte",
    "documentos-que-puedes-solicitar",
    "calendario-de-prestaciones",
    "tus-derechos",
    "a-quien-acudir",
    "plantillas-descargables",
]

_CATEGORIAS_RESUMEN = [
    {"slug": "documentos-que-deben-entregarte", "nombre": "Documentos que deben entregarte",
     "descripcion": "Tu empleador esta obligado por ley a entregarte estos documentos.",
     "icono": "bi-file-earmark-check", "color": "accent"},
    {"slug": "documentos-que-puedes-solicitar", "nombre": "Puedes solicitar",
     "descripcion": "Documentos que puedes pedir a tu empleador en cualquier momento.",
     "icono": "bi-file-earmark-arrow-up", "color": "accent"},
    {"slug": "calendario-de-prestaciones", "nombre": "Fechas importantes",
     "descripcion": "Calendario con las fechas clave de prestaciones sociales y obligaciones del empleador.",
     "icono": "bi-calendar-event", "color": "accent"},
    {"slug": "tus-derechos", "nombre": "Tus derechos",
     "descripcion": "Conoce tus derechos laborales explicados en lenguaje sencillo.",
     "icono": "bi-balance", "color": "success"},
    {"slug": "a-quien-acudir", "nombre": "¿A quien acudir?",
     "descripcion": "Entidades que protegen tus derechos laborales y como contactarlas.",
     "icono": "bi-building", "color": "success"},
    {"slug": "plantillas-descargables", "nombre": "Plantillas descargables",
     "descripcion": "Modelos listos para llenar y presentar ante tu empleador.",
     "icono": "bi-download", "color": "primary"},
]

_DOCUMENTOS_DEBEN_ENTREGAR = [
    {
        "slug": "desprendible-nomina",
        "nombre": "Desprendible de Nomina",
        "descripcion": "Resumen de lo que te pagan y te descuentan en cada periodo de pago.",
        "cuando": "En cada periodo de pago (quincenal o mensual, segun el contrato).",
        "fundamento_legal": "Art. 57 CST, numeral 4.",
        "explicacion_sencilla": (
            "Cada vez que te pagan, tu empleador debe entregarte un comprobante (papel o digital) "
            "donde se detalla cuanto ganaste, que te descontaron (salud, pension, retencion) y "
            "cuanto recibes al final. Si no te lo dan, estas en tu derecho de pedirlo."
        ),
        "tiene_plantilla": False,
    },
    {
        "slug": "certificacion-afiliacion",
        "nombre": "Certificacion de Afiliacion",
        "descripcion": "Constancia de que estas afiliado a la EPS, el fondo de pensiones (AFP) y la ARL.",
        "cuando": "Al momento de ingresar a trabajar.",
        "fundamento_legal": "Ley 100 de 1993, Art. 15 y 41.",
        "explicacion_sencilla": (
            "Cuando empiezas a trabajar, tu empleador te afilia a salud (EPS), pension (AFP) y "
            "riesgos laborales (ARL). Debe darte un papel que compruebe que estas afiliado. "
            "Guardalo, es tu respaldo si necesitas atencion medica o reclamar algo."
        ),
        "tiene_plantilla": False,
    },
    {
        "slug": "liquidacion-prestaciones",
        "nombre": "Liquidacion de Prestaciones",
        "descripcion": "Documento con el calculo de prima, cesantias, intereses y vacaciones.",
        "cuando": "Al terminar el contrato de trabajo.",
        "fundamento_legal": "Art. 249 y 306 del CST.",
        "explicacion_sencilla": (
            "Cuando te vas de la empresa (o te despiden), te deben entregar un documento con "
            "el calculo detallado de todo lo que te deben pagar: cesantias, prima de servicios, "
            "intereses de cesantias y vacaciones pendientes. Este documento es tu prueba legal."
        ),
        "tiene_plantilla": False,
    },
    {
        "slug": "paz-y-salvo-laboral",
        "nombre": "Paz y Salvo Laboral",
        "descripcion": "Declaracion de que no le debes nada a la empresa y ella no te debe nada.",
        "cuando": "Al finalizar la relacion laboral.",
        "fundamento_legal": "Principio general del derecho laboral colombiano.",
        "explicacion_sencilla": (
            "Es un documento donde la empresa certifica que cumpliste con todo y que no "
            "te adeuda nada, ni tu a ellos. Es importante porque te protege de reclamaciones "
            "futuras. Solicitalo cuando te retires."
        ),
        "tiene_plantilla": False,
    },
    {
        "slug": "carta-terminacion-contrato",
        "nombre": "Carta de Terminacion del Contrato",
        "descripcion": "Documento formal que notifica la finalizacion del contrato laboral.",
        "cuando": "Cuando hay despido, renuncia o terminacion del contrato.",
        "fundamento_legal": "Art. 62 del CST.",
        "explicacion_sencilla": (
            "Es una carta formal donde la empresa te informa que tu contrato ha terminado. "
            "Debe indicar la fecha, el motivo y las razones. Si fue despido, debe explicar "
            "por que. Guarda una copia, te servira si necesitas reclamar tus derechos."
        ),
        "tiene_plantilla": False,
    },
]

_DOCUMENTOS_SOLICITAR = [
    {
        "slug": "certificado-laboral",
        "nombre": "Certificado Laboral",
        "descripcion": "Documento que certifica donde trabajas, tu cargo, tiempo de servicio y salario.",
        "cuando": "Cuando lo necesites, no requieres justificacion.",
        "plazo_respuesta": "5 dias habiles.",
        "fundamento_legal": "Art. 57 numeral 7 del CST.",
        "explicacion_sencilla": (
            "Es un papel que demuestra que trabajas en la empresa, que cargo tienes, "
            "cuanto ganas y desde cuando. Lo necesitas para pedir creditos, arrendar "
            "un apartamento o para un nuevo empleo. Tu empleador esta obligado a darte "
            "este documento cuando se lo pidas."
        ),
        "tiene_plantilla": True,
        "slug_plantilla": "solicitud-certificado-laboral",
    },
    {
        "slug": "comprobantes-seguridad-social",
        "nombre": "Comprobantes de Pago de Seguridad Social",
        "descripcion": "Prueba de que la empresa esta pagando tu salud, pension y ARL.",
        "cuando": "En cualquier momento.",
        "plazo_respuesta": "Respuesta inmediata.",
        "fundamento_legal": "Ley 100 de 1993.",
        "explicacion_sencilla": (
            "Tu empleador debe pagar cada mes tu salud, pension y riesgos laborales. "
            "Tienes derecho a ver los comprobantes de pago para confirmar que si los esta "
            "pagando. Si no los paga, estas en riesgo de perder cobertura medica y pensional."
        ),
        "tiene_plantilla": True,
        "slug_plantilla": "solicitud-comprobantes-seguridad-social",
    },
    {
        "slug": "extracto-cesantias",
        "nombre": "Extracto de Cesantias",
        "descripcion": "Estado de cuanto dinero tienes acumulado en tu fondo de cesantias.",
        "cuando": "Al menos una vez al ano.",
        "plazo_respuesta": "Segun el fondo de cesantias.",
        "fundamento_legal": "Art. 99 Ley 50 de 1990.",
        "explicacion_sencilla": (
            "Cada ano, tu empleador consigna unas cesantias en un fondo que tu eliges. "
            "El fondo te debe enviar un extracto con cuanto dinero tienes. Revísalo para "
            "verificar que los valores estan correctos."
        ),
        "tiene_plantilla": False,
    },
    {
        "slug": "carta-recomendacion",
        "nombre": "Carta de Recomendacion Laboral",
        "descripcion": "Documento donde tu empleador describe tu desempeno y conducta.",
        "cuando": "Al finalizar el contrato, si la solicitas.",
        "plazo_respuesta": "No hay plazo legal, pero se entrega al finalizar.",
        "fundamento_legal": "No es obligatoria por ley, pero es comun en la practica.",
        "explicacion_sencilla": (
            "Aunque la ley no obliga a darla, muchas empresas la entregan. Es util para "
            "conseguir otro empleo porque describe como fue tu trabajo. Solicitala al "
            "momento de tu retiro."
        ),
        "tiene_plantilla": False,
    },
    {
        "slug": "solicitud-paz-y-salvo",
        "nombre": "Solicitud de Paz y Salvo",
        "descripcion": "Carta formal para pedir a la empresa que te expida el paz y salvo.",
        "cuando": "Al finalizar tu relacion laboral.",
        "plazo_respuesta": "Sin plazo legal especifico.",
        "fundamento_legal": "Principio general del derecho laboral.",
        "explicacion_sencilla": (
            "Si la empresa no te dio el paz y salvo cuando te fuiste, puedes enviarle esta "
            "solicitud por escrito. Es importante tener un registro de que lo pediste. "
            "Enviala por correo electronico o en fisico con acuse de recibo."
        ),
        "tiene_plantilla": True,
        "slug_plantilla": "solicitud-paz-y-salvo",
    },
]

_CALENDARIO = [
    {
        "fecha": "31 de enero",
        "titulo": "Pago de intereses sobre cesantias",
        "descripcion": (
            "El empleador debe consignar los intereses de las cesantias acumuladas "
            "del ano anterior en el fondo que elijas."
        ),
        "advertencia": (
            "Si no consigna a tiempo, debe pagarte una multa del 0.5% mensual sobre "
            "el valor no consignado."
        ),
    },
    {
        "fecha": "14 de febrero",
        "titulo": "Consignacion de cesantias",
        "descripcion": (
            "El empleador debe consignar las cesantias del ano anterior en el fondo "
            "de cesantias que hayas elegido."
        ),
        "advertencia": (
            "Si no consigna a tiempo, debe pagarte intereses desde el 15 de febrero "
            "hasta la fecha de consignacion real."
        ),
    },
    {
        "fecha": "30 de junio",
        "titulo": "Pago de la primera prima de servicios",
        "descripcion": (
            "El empleador debe pagar la primera prima de servicios correspondiente "
            "al primer semestre del ano. Es un pago equivalente a 15 dias de salario "
            "por cada semestre trabajado."
        ),
        "advertencia": (
            "El pago debe ser a mas tardar el 30 de junio. El retardo genera intereses "
            "a favor del trabajador."
        ),
    },
    {
        "fecha": "20 de diciembre",
        "titulo": "Pago de la segunda prima de servicios",
        "descripcion": (
            "El empleador debe pagar la segunda prima de servicios correspondiente "
            "al segundo semestre del ano."
        ),
        "advertencia": (
            "El pago debe ser a mas tardar el 20 de diciembre. Si el contrato termina "
            "antes, se paga la liquidacion correspondiente."
        ),
    },
    {
        "fecha": "Despues de completar un ano trabajando",
        "titulo": "Derecho a vacaciones",
        "descripcion": (
            "Despues de trabajar un ano completo, tienes derecho a 15 dias consecutivos "
            "de vacaciones remuneradas."
        ),
        "advertencia": (
            "Si el contrato termina antes del ano, te pagan los dias trabajados "
            "proporcionalmente (1.25 dias por mes)."
        ),
    },
    {
        "fecha": "Maximo 15 dias habiles despues del retiro",
        "titulo": "Pago de la liquidacion final",
        "descripcion": (
            "Al terminar el contrato, tu empleador debe pagarte todo lo que te debe: "
            "salario pendiente, cesantias, prima, vacaciones y, si aplica, indemnizacion."
        ),
        "advertencia": (
            "El plazo maximo es de 15 dias habiles desde la fecha de terminacion. "
            "El pago tardio genera sanciones para el empleador."
        ),
    },
]

_DERECHOS = [
    {
        "slug": "jornada-maxima",
        "titulo": "Jornada Maxima de Trabajo",
        "descripcion": (
            "La ley colombiana establece limites a cuantas horas puedes trabajar al dia "
            "y a la semana para proteger tu salud."
        ),
        "puntos": [
            "Jornada diurna: maximo 8 horas al dia y 48 horas a la semana.",
            "Con la Ley 2101 de 2021, la jornada maxima se reduce progresivamente a 42 horas semanales.",
            "El empleador no puede obligarte a trabajar mas horas sin pagarte extras.",
            "Si trabajas mas de las horas legales, esas horas deben pagarse como horas extra.",
        ],
    },
    {
        "slug": "recargos",
        "titulo": "Recargos por Horas Extras, Nocturnas, Dominicales y Festivos",
        "descripcion": (
            "Si trabajas en horarios especiales, tu pago debe incluir recargos adicionales. "
            "No es opcional, es obligatorio."
        ),
        "puntos": [
            "Hora extra diurna: recargo del 25% sobre la hora normal.",
            "Hora extra nocturna: recargo del 75% sobre la hora normal.",
            "Nocturnidad (desde las 7:00 PM): recargo del 35%.",
            "Trabajo dominical o festivo: recargo del 90% (Ley 2466 de 2025).",
            "Domingos y festivos entre las 1:00 PM y las 9:00 PM: recargo del 100%.",
            "Estos recargos no son negociables, son derechos irrenunciables.",
        ],
    },
    {
        "slug": "descanso-dominical",
        "titulo": "Descanso Dominical Obligatorio",
        "descripcion": (
            "Tienes derecho a descansar al menos un dia a la semana, que por lo general "
            "es el domingo."
        ),
        "puntos": [
            "Todo trabajador tiene derecho a un descanso minimo de un dia a la semana.",
            "Si tu empleador te obliga a trabajar todos los domingo sin excusa legal, "
            "esta incumpliendo la ley.",
            "En sectores como comercio o industria, los domingos se pagan con recargo.",
            "Si trabajas un domingo, ese dia debe compensarse con otro dia libre.",
        ],
    },
    {
        "slug": "dotacion",
        "titulo": "Dotacion de Trabajo",
        "descripcion": (
            "Tu empleador esta obligado a darte ropa y calzado adecuado para trabajar "
            "si tu salario no supera 2 SMLMV."
        ),
        "puntos": [
            "Si ganas 2 SMLMV o menos, tienes derecho a dotacion cada 4 meses.",
            "La dotacion incluye: dos juegos completos de ropa y un par de calzado.",
            "La empresa debe entregartela dentro de los primeros 6 meses de contrato.",
            "Si no te la dan, puedes reclamarla ante el Ministerio del Trabajo.",
        ],
    },
    {
        "slug": "licencias",
        "titulo": "Licencias Remuneradas",
        "descripcion": (
            "Tienes derecho a ausentarte del trabajo con pago en ciertos casos "
            "especiales. Son derechos, no favores."
        ),
        "puntos": [
            "Maternidad: 18 semanas remuneradas, prorrogables a 2 semanas mas.",
            "Paternidad: 2 semanas remuneradas (5 dias en empresas de menos de 50 empleados).",
            "Luto: 5 dias remunerados por muerte de familiar cercano.",
            "Calamidad domestica: 5 dias remunerados por emergencias familiares graves.",
            "Estas licencias no pueden ser descontadas de tu salario ni de tus vacaciones.",
        ],
    },
    {
        "slug": "acoso-laboral",
        "titulo": "Acoso Laboral (Mobbing)",
        "descripcion": (
            "Nadie tiene derecho a maltratarte en el trabajo. La ley protege tu dignidad "
            "y tu integridad."
        ),
        "puntos": [
            "Es toda conducta que afecta tu dignidad, integridad fisica o psicologica.",
            "Incluye: insultos, humillaciones, aislamiento, sobrecarga injustificada, amenazas.",
            "La Ley 1010 de 2006 tipifica el acoso laboral como falta grave.",
            "Puedes denunciar ante el Ministerio del Trabajo o directamente en un juzgado.",
            "El empleador es responsable de prevenir y actuar ante denuncias de acoso.",
        ],
    },
    {
        "slug": "prescripcion",
        "titulo": "Prescripcion de Derechos Laborales",
        "descripcion": (
            "Tienes un tiempo limitado para reclamar tus derechos despues de que "
            "se vulneran. No lo dejes pasar."
        ),
        "puntos": [
            "Los derechos laborales prescriben en 3 anos (Art. 488 del CST).",
            "Si te deben dinero y pasan 3 anos sin reclamar, pierdes el derecho.",
            "La liquidacion final debe pagarse dentro de los 15 dias habiles.",
            "Si no te pagan a tiempo, inicia el conteo de la prescripcion.",
            "Consejo: Reclama siempre dentro del tiempo. No esperes.",
        ],
    },
]

_ENTES = [
    {
        "nombre": "Inspector de Trabajo",
        "funcion": "Recibe denuncias laborales, realiza inspecciones y apoya en conciliaciones entre trabajador y empleador.",
        "contacto": "Puedes presentar tu queja en la oficina del Ministerio del Trabajo mas cercana a tu lugar de trabajo, o en linea a traves del portal web del Ministerio.",
    },
    {
        "nombre": "Ministerio del Trabajo",
        "funcion": "Brinda orientacion laboral gratuita, media en conflictos y vigila el cumplimiento de la legislacion laboral en todo el pais.",
        "contacto": "Linea 122 (nacional), portal web www.mintrabajo.gov.co, o acude a las oficinas regionales.",
    },
    {
        "nombre": "UGPP (Unidad de Gestion de Pensiones y Contribuciones Parafiscales)",
        "funcion": "Controla y recauda las contribuciones parafiscales de seguridad social (salud, pension, ARL, caja de compensacion).",
        "contacto": "Portal web www.ugpp.gov.co, o acude a las oficinas regionales. Puedes radicar quejas si tu empleador no esta pagando tu seguridad social.",
    },
    {
        "nombre": "Juzgado Laboral",
        "funcion": "Resuelve conflictos laborales cuando no hay acuerdo en la conciliacion. Es la via judicial para reclamar tus derechos.",
        "contacto": "Acude al juzgado de municipio o circuito laboral de tu jurisdicciones. El Ministerio del Trabajo puede orientarte sobre cual es.",
    },
]

_PLANTILLAS_BASE = [
    {
        "slug": "solicitud-certificado-laboral",
        "nombre": "Solicitud de Certificado Laboral",
        "descripcion": "Carta para solicitar a tu empleador el certificado laboral.",
        "campos": [
            {"nombre": "nombre_completo", "label": "Nombre completo", "tipo": "text", "requerido": True},
            {"nombre": "cedula", "label": "Cedula de ciudadania", "tipo": "text", "requerido": True},
            {"nombre": "cargo", "label": "Cargo que desempena", "tipo": "text", "requerido": True},
            {"nombre": "fecha", "label": "Fecha de solicitud", "tipo": "date", "requerido": True},
            {"nombre": "empresa", "label": "Nombre de la empresa", "tipo": "text", "requerido": True},
        ],
        "cuerpo": (
            "Ciudad, {fecha}\n\n"
            "Senores\n"
            "{empresa}\n"
            "Ciudad\n\n"
            "Ref: Solicitud de certificado laboral\n\n"
            "Cordial saludo.\n\n"
            "Yo, {nombre_completo}, identificado(a) con C.C. {cedula}, en mi calidad "
            "de {cargo} de la empresa {empresa}, solicito respetuosamente se me expida "
            "certificado laboral donde consten los datos de mi vinculacion, tiempo de "
            "servicio, cargo desempenado y salario devengado.\n\n"
            "Atentamente,\n\n\n"
            "____________________________\n"
            "{nombre_completo}\n"
            "C.C. {cedula}"
        ),
    },
    {
        "slug": "solicitud-paz-y-salvo",
        "nombre": "Solicitud de Paz y Salvo",
        "descripcion": "Carta para solicitar el paz y salvo laboral al finalizar tu contrato.",
        "campos": [
            {"nombre": "nombre_completo", "label": "Nombre completo", "tipo": "text", "requerido": True},
            {"nombre": "cedula", "label": "Cedula de ciudadania", "tipo": "text", "requerido": True},
            {"nombre": "cargo", "label": "Ultimo cargo desempenado", "tipo": "text", "requerido": True},
            {"nombre": "fecha_ingreso", "label": "Fecha de ingreso", "tipo": "date", "requerido": True},
            {"nombre": "fecha_retiro", "label": "Fecha de retiro", "tipo": "date", "requerido": True},
            {"nombre": "empresa", "label": "Nombre de la empresa", "tipo": "text", "requerido": True},
            {"nombre": "fecha", "label": "Fecha de la solicitud", "tipo": "date", "requerido": True},
        ],
        "cuerpo": (
            "Ciudad, {fecha}\n\n"
            "Senores\n"
            "{empresa}\n"
            "Ciudad\n\n"
            "Ref: Solicitud de paz y salvo laboral\n\n"
            "Cordial saludo.\n\n"
            "Yo, {nombre_completo}, identificado(a) con C.C. {cedula}, quien me desempeno "
            "como {cargo} en esta empresa desde el {fecha_ingreso}, me permito solicitar "
            "respetuosamente se me expida paz y salvo laboral, dado que mi fecha de retiro "
            "sera el {fecha_retiro}.\n\n"
            "Agradezco su gestion oportuna.\n\n"
            "Atentamente,\n\n\n"
            "____________________________\n"
            "{nombre_completo}\n"
            "C.C. {cedula}"
        ),
    },
    {
        "slug": "derecho-de-peticion-nomina",
        "nombre": "Derecho de Peticion por Nomina No Pagada",
        "descripcion": "Derecho de petición formal para reclamar el pago de tu nómina.",
        "campos": [
            {"nombre": "nombre_completo", "label": "Nombre completo", "tipo": "text", "requerido": True},
            {"nombre": "cedula", "label": "Cedula de ciudadania", "tipo": "text", "requerido": True},
            {"nombre": "empresa", "label": "Nombre de la empresa", "tipo": "text", "requerido": True},
            {"nombre": "direccion_empresa", "label": "Direccion de la empresa", "tipo": "text", "requerido": True},
            {"nombre": "periodos_pendientes", "label": "Periodos sin pagar (ej: junio 2026)", "tipo": "text", "requerido": True},
            {"nombre": "fecha", "label": "Fecha de la solicitud", "tipo": "date", "requerido": True},
        ],
        "cuerpo": (
            "Ciudad, {fecha}\n\n"
            "Senores\n"
            "{empresa}\n"
            "{direccion_empresa}\n\n"
            "Ref: Derecho de petición — Pago de nomina pendiente\n\n"
            "Cordial saludo.\n\n"
            "Yo, {nombre_completo}, identificado(a) con C.C. {cedula}, empleado(a) de "
            "esta empresa, ejerzo mi derecho de petición conforme al Art. 23 de la "
            "Constitucion Politica y la Ley 1755 de 2015, para solicitar respetuosamente:\n\n"
            "PRIMERO: Que se realice el pago inmediato de la nomina correspondiente "
            "a los periodos: {periodos_pendientes}.\n\n"
            "SEGUNDO: Que se presente el comprobante de pago (desprendible de nomina) "
            "con el desglose correspondiente.\n\n"
            "Solicito una respuesta de fondo dentro de los 15 dias habiles siguientes "
            "a la recepcion de esta peticion, conforme al Art. 14 de la Ley 1755 de 2015.\n\n"
            "Sin otro particular, quedo atento.\n\n"
            "Atentamente,\n\n\n"
            "____________________________\n"
            "{nombre_completo}\n"
            "C.C. {cedula}"
        ),
    },
    {
        "slug": "carta-de-renuncia",
        "nombre": "Carta de Renuncia Voluntaria",
        "descripcion": "Carta formal para presentar tu renuncia voluntaria al cargo.",
        "campos": [
            {"nombre": "nombre_completo", "label": "Nombre completo", "tipo": "text", "requerido": True},
            {"nombre": "cedula", "label": "Cedula de ciudadania", "tipo": "text", "requerido": True},
            {"nombre": "cargo", "label": "Cargo que desempena", "tipo": "text", "requerido": True},
            {"nombre": "fecha_ingreso", "label": "Fecha de ingreso", "tipo": "date", "requerido": True},
            {"nombre": "fecha_retiro", "label": "Fecha efectiva de retiro", "tipo": "date", "requerido": True},
            {"nombre": "empresa", "label": "Nombre de la empresa", "tipo": "text", "requerido": True},
            {"nombre": "ciudad", "label": "Ciudad", "tipo": "text", "requerido": True},
            {"nombre": "fecha", "label": "Fecha de la carta", "tipo": "date", "requerido": True},
        ],
        "cuerpo": (
            "{ciudad}, {fecha}\n\n"
            "Senores\n"
            "{empresa}\n"
            "Ciudad\n\n"
            "Ref: Renuncia voluntaria al cargo de {cargo}\n\n"
            "Cordial saludo.\n\n"
            "Por medio de la presente, yo, {nombre_completo}, identificado(a) con "
            "cedula de ciudadania {cedula}, de manera voluntaria y libre presento "
            "renuncia formal al cargo de {cargo} que vengo desempenando en {empresa} "
            "desde el {fecha_ingreso}, a partir del dia {fecha_retiro}, de conformidad "
            "con lo establecido en el articulo 47 del Codigo Sustantivo del Trabajo.\n\n"
            "Agradezco la oportunidad laboral brindada durante este tiempo y solicito "
            "respetuosamente se realice la liquidacion de mis prestaciones sociales "
            "conforme a la ley, asi como la expedicion de la carta de recomendacion laboral.\n\n"
            "Quedo atento(a) a las instrucciones para la entrega del cargo, dotacion "
            "y demas elementos a mi cargo.\n\n"
            "Atentamente,\n\n\n"
            "____________________________\n"
            "{nombre_completo}\n"
            "C.C. {cedula}"
        ),
    },
    {
        "slug": "solicitud-comprobantes-seguridad-social",
        "nombre": "Solicitud de Comprobantes de Seguridad Social",
        "descripcion": "Carta para solicitar las pruebas de pago de tu salud, pension y ARL.",
        "campos": [
            {"nombre": "nombre_completo", "label": "Nombre completo", "tipo": "text", "requerido": True},
            {"nombre": "cedula", "label": "Cedula de ciudadania", "tipo": "text", "requerido": True},
            {"nombre": "empresa", "label": "Nombre de la empresa", "tipo": "text", "requerido": True},
            {"nombre": "periodos", "label": "Periodos solicitados (ej: enero-junio 2026)", "tipo": "text", "requerido": True},
            {"nombre": "fecha", "label": "Fecha de la solicitud", "tipo": "date", "requerido": True},
        ],
        "cuerpo": (
            "Ciudad, {fecha}\n\n"
            "Senores\n"
            "{empresa}\n"
            "Ciudad\n\n"
            "Ref: Solicitud de comprobantes de pago de seguridad social\n\n"
            "Cordial saludo.\n\n"
            "Yo, {nombre_completo}, identificado(a) con C.C. {cedula}, empleado(a) "
            "de esta empresa, me permito solicitar respetuosamente la entrega de las "
            "copias de los comprobantes de pago de seguridad social (salud, pension y "
            "ARL) correspondientes a los periodos: {periodos}.\n\n"
            "Derecho de peticion conforme al Art. 23 de la Constitucion Politica "
            "y la Ley 1755 de 2015. Solicito respuesta dentro de los 15 dias habiles "
            "siguientes.\n\n"
            "Atentamente,\n\n\n"
            "____________________________\n"
            "{nombre_completo}\n"
            "C.C. {cedula}"
        ),
    },
    {
        "slug": "denuncia-no-consignacion-cesantias",
        "nombre": "Denuncia por No Consignacion de Cesantias",
        "descripcion": "Derecho de petición para denunciar que tu empleador no consigno tus cesantias.",
        "campos": [
            {"nombre": "nombre_completo", "label": "Nombre completo", "tipo": "text", "requerido": True},
            {"nombre": "cedula", "label": "Cedula de ciudadania", "tipo": "text", "requerido": True},
            {"nombre": "empresa", "label": "Nombre de la empresa", "tipo": "text", "requerido": True},
            {"nombre": "fondo_cesantias", "label": "Fondo de cesias elegido", "tipo": "text", "requerido": True},
            {"nombre": "periodos", "label": "Periodos no consignados", "tipo": "text", "requerido": True},
            {"nombre": "fecha", "label": "Fecha de la solicitud", "tipo": "date", "requerido": True},
        ],
        "cuerpo": (
            "Ciudad, {fecha}\n\n"
            "Senores\n"
            "{empresa}\n"
            "Ciudad\n\n"
            "Ref: Denuncia por no consignacion de cesantias\n\n"
            "Cordial saludo.\n\n"
            "Yo, {nombre_completo}, identificado(a) con C.C. {cedula}, empleado(a) "
            "de esta empresa, me dirijo a ustedes para denunciar que la empresa no "
            "ha consignado mis cesantias en el fondo {fondo_cesantias} correspondientes "
            "a los periodos: {periodos}.\n\n"
            "Conforme al Art. 99 de la Ley 50 de 1990, el empleador esta obligado a "
            "consignar las cesantias a mas tardar el 14 de febrero del ano siguiente. "
            "El incumplimiento genera intereses a favor del trabajador.\n\n"
            "Solicito se realice la consignacion inmediata y se presente el comprobante "
            "respecto. De lo contrario, me reservo el derecho de acudir al Ministerio "
            "del Trabajo y a la UGPP.\n\n"
            "Atentamente,\n\n\n"
            "____________________________\n"
            "{nombre_completo}\n"
            "C.C. {cedula}"
        ),
    },
    {
        "slug": "solicitud-liquidacion",
        "nombre": "Solicitud de Liquidacion de Prestaciones",
        "descripcion": "Carta para solicitar la liquidacion de prestaciones al terminar el contrato.",
        "campos": [
            {"nombre": "nombre_completo", "label": "Nombre completo", "tipo": "text", "requerido": True},
            {"nombre": "cedula", "label": "Cedula de ciudadania", "tipo": "text", "requerido": True},
            {"nombre": "cargo", "label": "Ultimo cargo desempenado", "tipo": "text", "requerido": True},
            {"nombre": "fecha_ingreso", "label": "Fecha de ingreso", "tipo": "date", "requerido": True},
            {"nombre": "fecha_retiro", "label": "Fecha de retiro", "tipo": "date", "requerido": True},
            {"nombre": "empresa", "label": "Nombre de la empresa", "tipo": "text", "requerido": True},
            {"nombre": "fecha", "label": "Fecha de la solicitud", "tipo": "date", "requerido": True},
        ],
        "cuerpo": (
            "Ciudad, {fecha}\n\n"
            "Senores\n"
            "{empresa}\n"
            "Ciudad\n\n"
            "Ref: Solicitud de liquidacion de prestaciones sociales\n\n"
            "Cordial saludo.\n\n"
            "Yo, {nombre_completo}, identificado(a) con C.C. {cedula}, quien me "
            "desempeno como {cargo} desde el {fecha_ingreso}, con fecha de retiro "
            "prevista para el {fecha_retiro}, solicito respetuosamente se realice "
            "la liquidacion completa de mis prestaciones sociales, incluyendo:\n\n"
            "1. Salario pendiente hasta la fecha de retiro.\n"
            "2. Cesantias e intereses.\n"
            "3. Prima de servicios proporcional.\n"
            "4. Vacaciones pendientes y proporcionales.\n"
            "5. Indemnizacion, si aplica.\n\n"
            "Conforme al Art. 65 del CST, esta liquidacion debe pagarse a mas tardar "
            "15 dias habiles despues de la terminacion del contrato.\n\n"
            "Atentamente,\n\n\n"
            "____________________________\n"
            "{nombre_completo}\n"
            "C.C. {cedula}"
        ),
    },
]


def _cargar_plantillas_json() -> list[dict]:
    path = os.path.join(DATA_DIR, "plantillas.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return _PLANTILLAS_BASE


def _guardar_plantillas_json(data: list[dict]):
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, "plantillas.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def inicializar_plantillas():
    path = os.path.join(DATA_DIR, "plantillas.json")
    if not os.path.exists(path):
        _guardar_plantillas_json(_PLANTILLAS_BASE)


def obtener_categorias_resumen() -> list[dict]:
    return list(_CATEGORIAS_RESUMEN)


def obtener_categoria(slug: str) -> dict | None:
    mapa = {
        "documentos-que-deben-entregarte": {
            "slug": "documentos-que-deben-entregarte",
            "nombre": "Documentos que deben entregarte",
            "descripcion": "Tu empleador esta obligado por ley a entregarte estos documentos.",
            "tipo_contenido": "documento",
            "elementos": _DOCUMENTOS_DEBEN_ENTREGAR,
        },
        "documentos-que-puedes-solicitar": {
            "slug": "documentos-que-puedes-solicitar",
            "nombre": "Puedes solicitar",
            "descripcion": "Documentos que puedes pedir a tu empleador.",
            "tipo_contenido": "documento",
            "elementos": _DOCUMENTOS_SOLICITAR,
        },
        "calendario-de-prestaciones": {
            "slug": "calendario-de-prestaciones",
            "nombre": "Calendario de Prestaciones",
            "descripcion": "Fechas clave de obligaciones del empleador durante el ano.",
            "tipo_contenido": "calendario",
            "elementos": _CALENDARIO,
        },
        "tus-derechos": {
            "slug": "tus-derechos",
            "nombre": "Tus Derechos Laborales",
            "descripcion": "Conoce tus derechos explicados en lenguaje sencillo.",
            "tipo_contenido": "derecho",
            "elementos": _DERECHOS,
        },
        "a-quien-acudir": {
            "slug": "a-quien-acudir",
            "nombre": "¿A quien acudir?",
            "descripcion": "Entidades que protegen tus derechos laborales.",
            "tipo_contenido": "ente",
            "elementos": _ENTES,
        },
        "plantillas-descargables": {
            "slug": "plantillas-descargables",
            "nombre": "Plantillas Descargables",
            "descripcion": "Modelos listos para llenar y presentar.",
            "tipo_contenido": "plantilla",
            "elementos": _cargar_plantillas_json(),
        },
    }
    return mapa.get(slug)


def obtener_documento(slug_categoria: str, slug_documento: str) -> dict | None:
    cat = obtener_categoria(slug_categoria)
    if not cat:
        return None
    for item in cat.get("elementos", []):
        if item.get("slug") == slug_documento:
            return item
    return None


def listar_plantillas() -> list[dict]:
    return _cargar_plantillas_json()


def obtener_plantilla(slug: str) -> dict | None:
    for p in _cargar_plantillas_json():
        if p.get("slug") == slug:
            return p
    return None


def renderizar_plantilla(cuerpo: str, datos: dict) -> str:
    resultado = cuerpo
    for key, value in datos.items():
        resultado = resultado.replace("{" + key + "}", str(value))
    return resultado


def generar_pdf_plantilla(slug: str, datos: dict) -> bytes | None:
    plantilla = obtener_plantilla(slug)
    if not plantilla:
        return None

    texto = renderizar_plantilla(plantilla["cuerpo"], datos)

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=2.5 * cm, rightMargin=2.5 * cm,
                            topMargin=2.5 * cm, bottomMargin=2.5 * cm)

    style_title = ParagraphStyle(
        "title", fontSize=14, leading=18, spaceAfter=8,
        textColor=colors.HexColor("#1a1d27"), fontName="Helvetica-Bold"
    )
    style_body = ParagraphStyle(
        "body", fontSize=10, leading=14, spaceAfter=4,
        textColor=colors.HexColor("#1e293b"), fontName="Helvetica"
    )

    elements = []
    elements.append(Paragraph(plantilla["nombre"], style_title))

    lineas = texto.split("\n")
    for linea in lineas:
        linea_limpia = linea.strip()
        if not linea_limpia:
            elements.append(Spacer(1, 4))
        else:
            linea_html = linea_limpia.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            elements.append(Paragraph(linea_html, style_body))

    doc.build(elements)
    return buf.getvalue()
