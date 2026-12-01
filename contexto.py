import re

from preprocesamiento import limpiar_texto

# nombre de cada intencion en palabras, se pega a la pregunta cuando es de seguimiento
TEMA = {
    "mapa_campus": "mapa del campus y edificios",
    "equipos_culturales": "equipos representativos culturales",
    "aliados_empresas": "empresas y organismos aliados de la UPQ",
    "mini_baja_sae": "equipo Mini Baja SAE", "haz_match_feria": "feria de empleabilidad HAZ MATCH", "diplomado_ia": "diplomado de inteligencia artificial", "mista_posgrado": "maestría MISTA 4.0",
    "movilidad_academica": "movilidad académica", "becas_tipos": "tipos de becas institucionales",
    "mado_posgrado": "maestría MADO", "salud_prevenimss": "programas de salud PREVENIMSS",
    "casilleros": "casilleros", "talleres_cocurriculares": "talleres co-curriculares", "aniversario_20": "aniversario de la UPQ",
    "acerca_upq": "la universidad UPQ", "acreditacion": "validez oficial y acreditación de la UPQ",
    "admision_documentos": "documentos de admisión", "admision_examen": "examen de admisión",
    "admision_nuevo_ingreso": "admisión de nuevo ingreso", "admision_pago_ficha": "pago de la ficha de admisión",
    "autoridades": "rectora y autoridades", "bajas": "baja temporal o voluntaria",
    "becas": "becas", "becas_convocatoria_fechas": "fechas de la convocatoria de becas",
    "becas_externas": "becas externas", "biblioteca": "biblioteca",
    "calendario_escolar": "calendario escolar", "cambio_carrera": "cambio de carrera",
    "carga_academica_altas_bajas": "carga académica, altas y bajas de materias",
    "carga_no_visible_epi": "carga académica que no se ve", "centro_idiomas": "centro de idiomas",
    "comida_cafeterias": "cafeterías y comida", "constancias_credencial": "constancias y credencial",
    "contacto": "contacto de la universidad", "contrasena_sii": "contraseña del SII",
    "correo_institucional_contrasena": "correo institucional", "costos": "costos",
    "cuatrimestres": "cuatrimestres", "deportes_cultura": "deportes y cultura",
    "descripcion_carreras": "descripción de las carreras", "directorio_extensiones": "directorio y extensiones",
    "educacion_continua": "educación continua", "encuentro_deportivo_cultural": "encuentro deportivo y cultural",
    "equivalencia": "equivalencia de estudios", "estacionamiento": "estacionamiento",
    "estadias": "estadías", "evaluaciones_calificaciones": "evaluaciones y calificaciones",
    "horarios": "horarios", "inscripcion_induccion": "inscripción e inducción",
    "laboratorios": "laboratorios", "lema_identidad": "lema y escudo",
    "logros_deportivos": "campeonatos deportivos", "mascota": "mascota",
    "modalidades_turnos": "modalidad y turnos", "no_vende": "qué vende la UPQ",
    "oferta_educativa": "carreras que ofrece la UPQ", "pago_reinscripcion_no_refleja": "pago de reinscripción que no aparece",
    "parciales_calificaciones_fechas": "fechas de parciales y calificaciones", "plan_estudios": "plan de estudios",
    "posgrados": "posgrados y maestrías", "propedeutico": "curso propedéutico",
    "recursamiento_etc": "recursamiento y ETC", "redes_sociales": "redes sociales",
    "reglamento_asistencia": "reglamento y asistencia", "reinscripcion": "reinscripción",
    "ruta_01": "transporte escolar ruta 01 Avenida de la Luz", "ruta_02": "transporte escolar ruta 02 Pedro Escobedo",
    "ruta_03": "transporte escolar ruta 03 Paseo Constituyentes", "ruta_04": "transporte escolar ruta 04 Bernardo Quintana",
    "ruta_05": "transporte escolar ruta 05 Pie de la Cuesta", "ruta_06": "transporte escolar ruta 06 Boulevard de las Américas",
    "ruta_publica": "transporte público Qrobús ruta C-42", "seguro_imss": "seguro médico e IMSS",
    "servicio_social": "servicio social", "sii_portal": "SII Sistema Integral de Información",
    "titulacion": "titulación", "transporte_escolar": "transporte escolar de la UPQ",
    "transporte_rutas": "rutas del transporte escolar", "tsu_modelo": "TSU técnico superior universitario",
    "ubicacion": "ubicación de la UPQ", "vacaciones_dias_no_laborables": "vacaciones y días sin clases",
    "ventajas_upq": "ventajas de la UPQ", "bchips_semiconductores": "programa B-CHIPS y semiconductores", "opiniones_usuarios": "opiniones de los usuarios sobre la UPQ", "visitas_campus": "visitas al campus",
}
SIN_CONTEXTO = {"saludo", "despedida", "fuera_de_tema", "identidad_bot", "capacidades_bot"}

GENERICAS = {"horarios", "costos", "contacto", "directorio_extensiones", "calendario_escolar"}

_MARCADORES = re.compile(
    r"^(y|e|pero|entonces|tambien|ademas|y si|y que|y como|y cuando|y donde|y cuanto)\b"
    r"|\b(eso|esto|esa|ese|esos|esas|ahi|alli|tambien|lo mismo)\b"
)


def es_seguimiento(pregunta):
    # empieza con "y...", dice "eso", "ahi", etc. o es muy corta
    limpia = limpiar_texto(pregunta)
    return bool(_MARCADORES.search(limpia)) or len(limpia.split()) <= 3


def tiene_marcador(pregunta):
    return bool(_MARCADORES.search(limpiar_texto(pregunta)))


def clasificar(pregunta, modelo, vectorizador, umbral, ultima_intencion=None):
    # regresa (intencion, confianza, uso_contexto); intencion = None si no pasa el umbral
    proba = modelo.predict_proba(vectorizador.transform([pregunta]))[0]
    intencion, confianza = modelo.classes_[proba.argmax()], float(proba.max())

    # saludos y cosas fuera de tema no usan el tema anterior
    if intencion in SIN_CONTEXTO and confianza >= (0.90 if intencion == "fuera_de_tema" else umbral):
        return intencion, confianza, False
    if ultima_intencion in TEMA and ultima_intencion not in SIN_CONTEXTO and es_seguimiento(pregunta):
        con_tema = f"{pregunta} {TEMA[ultima_intencion]}"
        p2 = modelo.predict_proba(vectorizador.transform([con_tema]))[0]
        i2, c2 = modelo.classes_[p2.argmax()], float(p2.max())
        # si sale el mismo tema le bajamos un poco al umbral
        mismo_tema = i2 == ultima_intencion and c2 >= umbral - 0.25
        if i2 not in SIN_CONTEXTO and (c2 >= umbral or mismo_tema) and (
            confianza < umbral
            or intencion == "fuera_de_tema"
            or (i2 == ultima_intencion and (confianza < 0.60 or (tiene_marcador(pregunta) and (confianza < 0.90 or intencion in GENERICAS))))
        ):
            return i2, c2, True
    return (intencion if confianza >= umbral else None), confianza, False
