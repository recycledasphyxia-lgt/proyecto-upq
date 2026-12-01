import re
import unicodedata

# abreviaturas y faltas comunes
ABREVIATURAS = {
    "repres": "representativos", "represent": "representativos", "reps": "representativos",
    "uni": "universidad", "unis": "universidades", "profe": "profesor", "profes": "profesores",
    "inge": "ingenieria", "bibli": "biblioteca", "ofi": "oficina",
    "info": "informacion", "inscri": "inscripcion", "reinscri": "reinscripcion",
    "q": "que", "k": "que", "ke": "que", "xq": "porque", "pq": "porque", "porq": "porque", "xke": "porque", "porke": "porque",
    "tmb": "tambien", "tb": "tambien", "tbn": "tambien", "dnd": "donde", "dnde": "donde",
    "pa": "para", "xfa": "por favor", "pls": "por favor", "pfv": "por favor",
    "kien": "quien", "kuando": "cuando", "kuanto": "cuanto", "komo": "como", "kiero": "quiero",
    "ola": "hola", "ay": "hay", "bekas": "becas", "beka": "beca", "carrea": "carrera", "karrera": "carrera",
    "karreras": "carreras", "ubikacion": "ubicacion", "telefono": "telefono", "ps": "pues",
}

SINONIMOS = {
    "ofrece": "tiene", "ofrecen": "tienen", "imparte": "tiene", "imparten": "tienen",
    "manejan": "tienen", "maneja": "tiene", "licenciaturas": "carreras",
    "camion": "transporte", "camiones": "transporte", "autobus": "transporte", "autobuses": "transporte",
    "colegiatura": "costo", "colegiaturas": "costos",
    "chatbot": "bot", "robot": "bot", "robots": "bot",
    "especialidades": "carreras", "platicame": "hablame", "cuentame": "hablame",
    "contestas": "respondes", "contestar": "responder", "contesta": "responde", "maquina": "bot", "clave": "contrasena",
    "plantel": "universidad", "escuela": "universidad", "politecnica": "upq",
}

# frases completas (ya sin acentos)
FRASES = [
    (r"\bprogramas (academicos|educativos|de estudio)\b", "carreras"),
    (r"\b(apoyos?|ayudas?) (economicos?|financieros?)\b", "becas"),
    (r"\bque (puedo )?estudiar\b", "que carreras hay"),
    (r"\bopciones (para|de) estudiar\b", "carreras"),
    (r"\bopciones de estudio\b", "carreras"),
    (r"\bde que trata\b", "que es"),
    (r"\bque estudios\b", "que carreras"),
    (r"\blista de (ingenierias|carreras)\b", "carreras"),
    (r"\bayuda para pagar\b", "becas para pagar"),
    (r"\bnumero de (la )?universidad\b", "telefono de la universidad"),
    (r"\bme echas la mano\b", "me ayudas"),
    (r"\bplaticar contigo\b", "preguntarte"),
    (r"\bquien manda\b", "quien es la rectora"),
]


def limpiar_texto(texto):
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    palabras = [ABREVIATURAS.get(p, p) for p in texto.split()]
    texto = " ".join(SINONIMOS.get(p, p) for p in palabras)
    for patron, reemplazo in FRASES:
        texto = re.sub(patron, reemplazo, texto)
    return texto
