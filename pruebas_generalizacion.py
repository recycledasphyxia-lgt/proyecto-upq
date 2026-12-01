# sinonimos y frases coloquiales
import joblib

m = joblib.load("modelo.pkl")
v = joblib.load("vectorizador.pkl")
U = 0.40
T = [
    # carreras
    ("¿Qué carreras ofrece la uni?", "oferta_educativa"),
    ("q estudios dan", "oferta_educativa"),
    ("¿qué programas académicos manejan?", "oferta_educativa"),
    ("¿qué licenciaturas e ingenierías imparten?", "oferta_educativa"),
    ("que puedo estudiar ahi", "oferta_educativa"),
    ("ke carreras tienen en la upq", "oferta_educativa"),
    ("cuales son las opciones para estudiar", "oferta_educativa"),
    ("me gustaria saber las carreras disponibles", "oferta_educativa"),

    ("¿quién eres?", "identidad_bot"),
    ("cual es tu nombre", "identidad_bot"),
    ("eres un robot?", "identidad_bot"),
    ("como te llamas", "identidad_bot"),
    ("¿qué puedes hacer?", "capacidades_bot"),
    ("para que sirves", "capacidades_bot"),
    ("¿en qué me puedes ayudar?", "capacidades_bot"),
    ("que temas manejas", "capacidades_bot"),
    ("ayuda", "capacidades_bot"),
    ("cuentame de la universidad", "acerca_upq"),
    ("de q trata la upq", "acerca_upq"),
    ("informacion general de la upq", "acerca_upq"),
    ("hablame de la uni", "acerca_upq"),
    # admision, costos, becas...
    ("como me inscribo a la uni", "admision_nuevo_ingreso"),
    ("quiero entrar a la upq, que hago", "admision_nuevo_ingreso"),
    ("cuanto hay que pagar por estudiar ahi", "costos"),
    ("cuanto sale la colegiatura", "costos"),
    ("hay apoyos economicos para estudiantes", "becas|becas_tipos"),
    ("como saco una beca", "becas|becas_tipos|becas_convocatoria_fechas"),
    ("en que parte queda la universidad", "ubicacion"),
    ("como llego a la upq en camion", "ubicacion|ruta_publica|transporte_escolar"),
    ("a q hora entran y salen", "horarios"),
    ("a que numero puedo llamar", "contacto|directorio_extensiones"),
    ("quien manda en la uni", "autoridades"),
    ("hay camiones para llevar a los alumnos", "transporte_escolar|transporte_rutas"),
    ("se puede estudiar una maestria", "posgrados"),
    ("donde puedo comer dentro de la escuela", "comida_cafeterias"),
    ("hay equipos de futbol o basquet", "deportes_cultura"),
    ("cuando hay vacaciones", "vacaciones_dias_no_laborables"),
    ("tienen biblioteca", "biblioteca"),
    ("me puedo cambiar de carrera", "cambio_carrera"),
    ("donde hago mis practicas profesionales", "estadias|servicio_social"),
    ("que ingenierias tienen turno vespertino", "modalidades_turnos|oferta_educativa"),
    ("olvide mi contraseña del sii", "contrasena_sii"),
    ("la upq es buena", "ventajas_upq|opiniones_usuarios|acerca_upq"),
    ("la uni tiene validez oficial", "acreditacion"),
    # estas no las debe contestar
    ("cuanto cuesta un iphone", "FUERA"),
    ("quien gano el partido de anoche", "FUERA"),
]


NUEVAS = [
    ("¿qué carreras da la uni?", "oferta_educativa"),
    ("¿qué estudios puedo cursar en la upq?", "oferta_educativa"),
    ("¿cuál es la lista de ingenierías de la universidad?", "oferta_educativa"),
    ("¿qué especialidades manejan?", "oferta_educativa"),
    ("¿tú quién eres exactamente?", "identidad_bot"),
    ("¿tienes algún nombre?", "identidad_bot"),
    ("¿te hizo una persona o eres una máquina?", "identidad_bot"),
    ("¿qué tipo de preguntas contestas?", "capacidades_bot"),
    ("¿con qué cosas me echas la mano?", "capacidades_bot"),
    ("¿de qué puedo platicar contigo?", "capacidades_bot"),
    ("platícame de la upq", "acerca_upq"),
    ("¿qué onda con la universidad politécnica?", "acerca_upq"),
    ("¿qué datos generales tiene la upq?", "acerca_upq"),
    ("¿qué trámites debo hacer para ser aceptado en la uni?", "admision_nuevo_ingreso|admision_documentos"),
    ("quiero estudiar en la upq, ¿por dónde empiezo?", "admision_nuevo_ingreso"),
    ("¿cuánto debo desembolsar por cuatrimestre?", "costos"),
    ("¿cuál es el precio de estudiar una ingeniería ahí?", "costos"),
    ("¿hay alguna ayuda para pagar mis estudios?", "becas|becas_tipos|becas_externas"),
    ("¿en qué dirección está la universidad?", "ubicacion|contacto"),
    ("¿cuál es el número de la uni?", "contacto|directorio_extensiones"),
    ("¿a qué hora abre la upq?", "horarios"),
    ("¿hay camión que me lleve a la upq?", "transporte_escolar|transporte_rutas|ubicacion|ruta_publica"),
    ("¿se puede hacer una maestría ahí?", "posgrados"),
    ("¿hay lugares para almorzar dentro del campus?", "comida_cafeterias"),
    ("¿puedo entrar a un equipo de voleibol?", "deportes_cultura|equipos_culturales"),
    ("¿qué días no hay clases?", "vacaciones_dias_no_laborables|calendario_escolar"),
    ("¿dónde puedo estudiar y pedir libros?", "biblioteca"),
    ("¿puedo cambiar de ingeniería después de entrar?", "cambio_carrera"),
    ("¿la upq es reconocida por la sep?", "acreditacion"),
    ("¿cómo me doy de baja de una materia?", "carga_academica_altas_bajas|bajas"),
    ("no recuerdo mi clave del sii", "contrasena_sii|sii_portal"),
    ("¿cómo es el proceso para titularme?", "titulacion"),
    ("¿cuándo me toca reinscribirme?", "reinscripcion|calendario_escolar"),
    ("¿quién es la persona que dirige la universidad?", "autoridades"),
    ("cuánto cuesta un taco en la esquina", "FUERA"),
    ("¿cuál es la capital de Francia?", "FUERA"),
]


def evaluar(nombre, casos):
    bien = 0
    mal = []
    for q, esp in casos:
        p = m.predict_proba(v.transform([q]))[0]
        i = p.argmax()
        c = p[i]
        pred = m.classes_[i]
        res = "FUERA" if (c < U or pred == "fuera_de_tema") else pred
        if res in esp.split("|"):
            bien += 1
        else:
            mal.append((q, esp, res, round(float(c), 2)))
    print(f"{nombre}: {bien} / {len(casos)} (umbral {U})")
    for x in mal:
        print("  FALLA:", x)


evaluar("Casos del reporte", T)
evaluar("Frases nuevas (no están en el corpus)", NUEVAS)
raise SystemExit
bien = 0
mal = []
for q, esp in T:
    p = m.predict_proba(v.transform([q]))[0]
    i = p.argmax()
    c = p[i]
    pred = m.classes_[i]
    res = "FUERA" if (c < U or pred == "fuera_de_tema") else pred
    if res in esp.split("|"):
        bien += 1
    else:
        mal.append((q, esp, res, round(float(c), 2)))
print(f"Aciertos: {bien} / {len(T)} (umbral {U})")
for x in mal:
    print("  FALLA:", x)
