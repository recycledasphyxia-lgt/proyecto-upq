import joblib

from contexto import clasificar

modelo = joblib.load("modelo.pkl")
vectorizador = joblib.load("vectorizador.pkl")
UMBRAL = 0.40

CASOS = [
    # (tema anterior, pregunta, esperado)
    ("transporte_escolar", "¿y cuánto cuesta?", "transporte_escolar|costos"),
    ("transporte_escolar", "¿y cuándo es el sorteo?", "transporte_escolar"),
    ("transporte_escolar", "¿y eso cuánto cuesta?", "transporte_escolar|costos"),
    ("reinscripcion", "¿y cuánto cuesta?", "reinscripcion|costos"),
    ("reinscripcion", "¿y cuándo es?", "reinscripcion"),
    ("reinscripcion", "¿y qué requisitos piden?", "reinscripcion"),
    ("becas", "¿y cuándo abren?", "becas_convocatoria_fechas|becas"),
    ("becas", "¿y qué documentos piden?", "becas|admision_documentos"),
    ("estadias", "¿y cuánto dura?", "estadias"),
    ("posgrados", "¿y cuánto cuesta?", "posgrados"),
    ("ruta_01", "¿y a qué hora pasa?", "ruta_01"),
    ("ruta_03", "¿y en la tarde?", "ruta_03"),
    ("biblioteca", "¿y el horario?", "biblioteca"),
    ("comida_cafeterias", "¿y a qué hora abren?", "comida_cafeterias"),
    ("estacionamiento", "¿y cuánto cuesta?", "estacionamiento"),
    ("servicio_social", "¿y cuántas horas son?", "servicio_social"),
    ("titulacion", "¿y cuánto cuesta?", "titulacion"),
    ("equivalencia", "¿y qué documentos necesito?", "equivalencia"),
    ("laboratorios", "¿y son gratis?", "laboratorios"),
    ("deportes_cultura", "¿y cómo me inscribo?", "deportes_cultura"),
    ("centro_idiomas", "¿y cuánto cuesta?", "centro_idiomas"),
    ("bajas", "¿y hasta cuándo puedo?", "bajas"),
    ("cambio_carrera", "¿y cuánto cuesta?", "cambio_carrera"),

    ("transporte_escolar", "¿quién es la rectora?", "autoridades"),
    ("transporte_escolar", "¿cuánto cuesta la reinscripción?", "reinscripcion|costos"),
    ("becas", "¿y la rectora quién es?", "autoridades"),
    ("becas", "¿cómo llego a la UPQ?", "ubicacion"),
    ("becas", "¿y qué ruta de qrbus me lleva?", "ruta_publica"),
    ("ubicacion", "¿y cómo llego en camión?", "ruta_publica|ubicacion"),
    ("transporte_escolar", "quien es kanye west", "fuera_de_tema"),
    ("transporte_escolar", "dime un chiste", "fuera_de_tema"),
    ("becas", "hola", "saludo"),
    ("becas", "gracias", "despedida"),
    (None, "¿y cuánto cuesta?", "FUERA|costos"),

    ("ubicacion", "¿Hay transporte escolar?", "transporte_escolar"),
    ("ruta_publica", "¿Hay transporte escolar?", "transporte_escolar"),
    ("ruta_publica", "¿Qué deportes hay?", "deportes_cultura"),
    ("ubicacion", "¿Dónde puedo comer?", "comida_cafeterias"),
    ("ubicacion", "¿Cuánto cuesta estudiar?", "costos"),
    ("becas", "¿Dónde dejo mi carro?", "estacionamiento"),
]

bien = 0
for ultimo, pregunta, esperado in CASOS:
    intencion, confianza, uso_contexto = clasificar(pregunta, modelo, vectorizador, UMBRAL, ultimo)
    resultado = intencion or "FUERA"
    ok = resultado in esperado.split("|")
    bien += ok
    if not ok:
        print(f"MAL  [{ultimo}] {pregunta} -> {resultado} ({confianza:.2f})")
print(f"Aciertos: {bien} / {len(CASOS)}")
