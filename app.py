import base64
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from contexto import SIN_CONTEXTO, clasificar

UMBRAL = 0.40
REGISTRO = BASE / "preguntas_sin_respuesta.csv"


def buscar_avatar():
    # por si no estan los svg
    for extension in ("png", "jpg", "jpeg", "webp", "gif"):
        ruta = BASE / "assets" / f"cardenal.{extension}"
        if ruta.exists():
            return str(ruta)
    return None


AVATAR = buscar_avatar()
MENSAJE_BIENVENIDA = (
    "¡Hola! Soy el asistente virtual de la Universidad Politécnica de Querétaro. "
    "Pregúntame sobre carreras, admisión, becas, ubicación, contacto, servicio social, "
    "estadías, titulación y más."
)
MENSAJE_FALLBACK = (
    "No encontré una respuesta segura para tu pregunta. Puedes escribirla con otras palabras o elegir uno de estos temas: "
    "carreras, admisión, costos, becas, transporte, ubicación o contacto. "
    "Para más información llama al conmutador (442) 101 90 00 en horario de atención (de lunes a viernes) "
    "y pide que te comuniquen con el área correspondiente, o escribe a recepcion@upq.mx. "
    "También puedes seguir a la UPQ en sus redes oficiales: Facebook Universidad Politécnica de Querétaro, "
    "Instagram @SoyUPQ, X @UPQoficial y TikTok @upqoficial."
)

TEMAS_FALLBACK = [
    ("Carreras", "¿Qué carreras hay?"),
    ("Admisión", "¿Cómo es el proceso de admisión?"),
    ("Costos", "¿Cuánto cuesta estudiar?"),
    ("Becas", "¿Qué becas hay?"),
    ("Transporte", "¿Hay transporte escolar?"),
    ("Ubicación", "¿Cómo llego a la UPQ?"),
    ("Contacto", "¿Cuál es el teléfono de la UPQ?"),
]


def registrar_sin_respuesta(pregunta, modelo, vectorizador):
    try:
        proba = modelo.predict_proba(vectorizador.transform([pregunta]))[0]
        nuevo = not REGISTRO.exists()
        with open(REGISTRO, "a", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            if nuevo:
                w.writerow(["fecha", "pregunta", "intencion_probable", "confianza", "intencion_correcta"])
            w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), pregunta, modelo.classes_[proba.argmax()],
                        f"{proba.max():.2f}", ""])
    except OSError:
        pass


@st.cache_resource
def cargar_recursos():
    modelo = joblib.load(BASE / "modelo.pkl")
    vectorizador = joblib.load(BASE / "vectorizador.pkl")
    corpus = pd.read_csv(BASE / "corpus_upq.csv", encoding="utf-8-sig")
    respuestas = corpus.drop_duplicates("intencion").set_index("intencion")["respuesta"]
    return modelo, vectorizador, respuestas


def responder(pregunta, modelo, vectorizador, respuestas, umbral=UMBRAL, ultima_intencion=None):
    intencion, confianza, uso_contexto = clasificar(pregunta, modelo, vectorizador, umbral, ultima_intencion)
    if intencion is None:
        return MENSAJE_FALLBACK, None, confianza, False
    return respuestas[intencion], intencion, confianza, uso_contexto


def ultimo_tema(mensajes):
    # busca el ultimo tema que respondio el bot
    for mensaje in reversed(mensajes):
        intencion = mensaje.get("intencion")
        if mensaje["rol"] == "assistant" and intencion and intencion not in SIN_CONTEXTO:
            return intencion
        if mensaje["rol"] == "assistant" and "confianza" in mensaje and (intencion is None or intencion == "fuera_de_tema"):
            return None
    return None


# imagenes que salen con algunas respuestas
IMAGENES = {
    "ruta_publica": ("ruta_c42.png", "Ruta C-42 (Hacienda La Gloria – Colinas de La Piedad), tomada de Moovit. Referencia no oficial de la UPQ.", 420),
    "ubicacion": ("ruta_c42.png", "Si vas en transporte público: ruta C-42 con parada en la UPQ (Moovit, referencia no oficial).", 420),
    "mapa_campus": ("mapa_campus.png", "Mapa del campus de la UPQ (haz clic en la imagen para ampliarla).", 640),
    "estacionamiento": ("mapa_campus.png", "Mapa del campus de la UPQ (haz clic en la imagen para ampliarla).", 640),
    "biblioteca": ("mapa_campus.png", "Mapa del campus de la UPQ (haz clic en la imagen para ampliarla).", 640),
    "comida_cafeterias": ("mapa_campus.png", "Mapa del campus de la UPQ (haz clic en la imagen para ampliarla).", 640),
    "deportes_cultura": ("mapa_campus.png", "Mapa del campus de la UPQ (haz clic en la imagen para ampliarla).", 640),
    "talleres_cocurriculares": ("mapa_campus.png", "Mapa del campus de la UPQ (haz clic en la imagen para ampliarla).", 640),
}


def mostrar_mensaje(mensaje, mostrar_detalle, indice=0, animar=False):
    with st.chat_message(mensaje["rol"], avatar=avatar_cardenal(animar) if mensaje["rol"] == "assistant" else None):
        if animar:
            hueco, acumulado = st.empty(), ""
            palabras = mensaje["texto"].split(" ")
            pausa = min(0.03, 3.0 / max(len(palabras), 1))
            for palabra in palabras:
                acumulado += palabra + " "
                hueco.markdown(acumulado)
                time.sleep(pausa)
            hueco.markdown(mensaje["texto"])
        else:
            st.write(mensaje["texto"])
        imagen = IMAGENES.get(mensaje.get("intencion"))
        if imagen and (BASE / "assets" / imagen[0]).exists():
            st.image(str(BASE / "assets" / imagen[0]), caption=imagen[1], width=imagen[2])
        if mensaje["rol"] == "assistant" and mensaje.get("intencion") is None and "confianza" in mensaje:
            columnas = st.columns(len(TEMAS_FALLBACK))
            for col, (titulo, pregunta) in zip(columnas, TEMAS_FALLBACK):
                col.button(titulo, key=f"fb_{indice}_{titulo}", on_click=pedir, args=(pregunta,), use_container_width=True)
        if mostrar_detalle and mensaje.get("confianza") is not None:
            intencion = mensaje.get("intencion") or "fallback"
            contexto = " · usó el tema anterior" if mensaje.get("contexto") else ""
            st.caption(f"Intención: {intencion} · confianza: {mensaje['confianza']:.2f}{contexto}")


def aplicar_marca_agua():
    ruta = BASE / "assets" / "marca_agua.png"
    if not ruta.exists():
        return
    datos = base64.b64encode(ruta.read_bytes()).decode()
    st.markdown(
        f"""<style>
        .stApp::before {{
            content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
            background: url(data:image/png;base64,{datos}) center 55% / 420px no-repeat;
            opacity: 0.07;
        }}
        </style>""",
        unsafe_allow_html=True,
    )


ESTILO_UPQ = """<style>
:root { --azul:#002D72; --rojo:#BA0C2F; --gris:#6C757D; --oscuro:#212529; --claro:#EFEFEF; }
.stApp { background: var(--claro); color: var(--oscuro); }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.2rem; max-width: 900px; }
/* encabezado */
.upq-barra { display:flex; gap:6px; margin-bottom:.8rem; }
.upq-barra span { height:12px; flex:1; max-width:90px; }
.upq-barra .a { background:var(--azul); border-radius:25px 0 0 25px; }
.upq-barra .g { background:var(--gris); }
.upq-barra .r { background:var(--rojo); border-radius:0 25px 25px 0; }
.upq-titulo { display:flex; align-items:center; gap:14px; margin:.2rem 0 1rem 0; }
.upq-titulo h1 { margin:0; padding:0; font-size:2.1rem; font-weight:800; color:var(--azul); line-height:1.1; }
.upq-titulo h1 b { color:var(--rojo); }
.upq-titulo p { margin:.15rem 0 0 0; color:var(--gris); font-size:.95rem; }
/* avatar */
[data-testid="stChatMessageAvatarAssistant"] { background: transparent !important; width:3.2rem; height:3.2rem; }
[data-testid="stChatMessageAvatarAssistant"] img { width:3.2rem; height:3.2rem; object-fit:contain; border-radius:0; }
[data-testid="stSidebar"] { background: var(--azul); }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#fff; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.3); }
/* botones */
.stButton > button { border-radius:25px; border:2px solid var(--azul); background:#fff; color:var(--azul); font-weight:600; transition:.15s; }
.stButton > button:hover { background:var(--rojo); border-color:var(--rojo); color:#fff; }
.stButton > button:hover * { color:#fff !important; }
[data-testid="stSidebar"] .stButton > button { border-color:#fff; background:rgba(255,255,255,.95); }
[data-testid="stSidebar"] .stButton > button * { color:var(--azul) !important; }
[data-testid="stSidebar"] .stButton > button:hover * { color:#fff !important; }
[data-testid="stChatMessage"] { background:#fff; border-radius:18px; border-left:6px solid var(--rojo);
    box-shadow:0 2px 8px rgba(0,45,114,.12); padding:.9rem 1rem; margin-bottom:.7rem; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background:var(--azul); border-left:none; border-right:6px solid var(--rojo); }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) *,
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) * { color:#fff; }
[data-testid="stChatMessage"] .stButton > button * { color:inherit; }
[data-testid="stChatInput"] { border:2px solid var(--azul); border-radius:25px; background:#fff; }
[data-testid="stChatInput"] button { background:var(--azul); border-radius:50%; }
[data-testid="stChatInput"] button:hover { background:var(--rojo); }
</style>"""


def avatar_cardenal(hablando=False):
    ruta = BASE / "assets" / ("cardenal_habla.svg" if hablando else "cardenal_quieto.svg")
    return str(ruta) if ruta.exists() else AVATAR


def dibujar_cabecera():
    st.markdown(
        """<div class="upq-barra"><span class="a"></span><span class="g"></span><span class="r"></span></div>
        <div class="upq-titulo"><div>
        <h1>¡Pregúntale a la <b>UPQ</b>!</h1>
        <p>Asistente virtual · Universidad Politécnica de Querétaro</p></div></div>""",
        unsafe_allow_html=True,
    )


def aplicar_estilo_upq():
    st.markdown(ESTILO_UPQ, unsafe_allow_html=True)


SUGERENCIAS = [
    ("Para entrar", ["¿Cómo es el proceso de admisión?", "¿Qué carreras hay?", "¿Cuánto cuesta estudiar?"]),
    ("Siendo alumno", ["¿Cuándo es la reinscripción?", "¿Qué becas hay?", "Calendario escolar"]),
    ("Llegar y estar en la UPQ", ["¿Cómo llego a la UPQ?", "¿Hay transporte escolar?", "¿Dónde dejo mi carro?", "¿Dónde puedo comer?"]),
    ("Conocer la UPQ", ["¿Quién es la rectora?", "¿Qué deportes hay?"]),
]


def pedir(pregunta):
    st.session_state.pendiente = pregunta


def main():
    st.set_page_config(page_title="Asistente UPQ", page_icon=avatar_cardenal(False))
    aplicar_marca_agua()
    aplicar_estilo_upq()
    dibujar_cabecera()

    modelo, vectorizador, respuestas = cargar_recursos()

    with st.sidebar:
        st.header("Opciones")
        mostrar_detalle = st.toggle("Mostrar intención y confianza", value=False)
        umbral = st.slider("Umbral de confianza (fallback)", 0.10, 0.90, UMBRAL, 0.05)
        if st.button("Borrar conversación"):
            st.session_state.mensajes = []
            st.rerun()
        st.divider()
        st.subheader("Preguntas sugeridas")
        for grupo, preguntas in SUGERENCIAS:
            st.caption(grupo)
            for i, texto in enumerate(preguntas):
                st.button(texto, key=f"sug_{grupo}_{i}", on_click=pedir, args=(texto,), use_container_width=True)

    if "mensajes" not in st.session_state or not st.session_state.mensajes:
        st.session_state.mensajes = [{"rol": "assistant", "texto": MENSAJE_BIENVENIDA}]

    for indice, mensaje in enumerate(st.session_state.mensajes):
        mostrar_mensaje(mensaje, mostrar_detalle, indice)

    pregunta = st.chat_input("Escribe tu pregunta sobre la UPQ") or st.session_state.pop("pendiente", None)
    if pregunta:
        entrada = {"rol": "user", "texto": pregunta}
        texto, intencion, confianza, uso_contexto = responder(
            pregunta, modelo, vectorizador, respuestas, umbral, ultimo_tema(st.session_state.mensajes)
        )
        salida = {"rol": "assistant", "texto": texto, "intencion": intencion, "confianza": confianza,
                  "contexto": uso_contexto}
        if intencion is None:
            registrar_sin_respuesta(pregunta, modelo, vectorizador)
        st.session_state.mensajes.extend([entrada, salida])
        total = len(st.session_state.mensajes)
        mostrar_mensaje(entrada, mostrar_detalle, total - 2)
        mostrar_mensaje(salida, mostrar_detalle, total - 1, animar=True)


if __name__ == "__main__":
    main()
