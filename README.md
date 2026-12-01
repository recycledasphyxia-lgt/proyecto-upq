# Asistente virtual UPQ

Tarea Especial 2/2 - Aprendizaje supervisado

Chatbot que contesta preguntas frecuentes de la Universidad Politécnica de Querétaro. Usa TF-IDF + Regresión Logística (scikit-learn) y la interfaz está hecha en Streamlit. Todo corre local, no usa ninguna API.

Equipo:
- Axel Fabricio Colchado Juárez
- Jesús Iglesias Heredia
- Emmanuel Ramírez Rosales

## Cómo funciona

```
pregunta -> limpieza -> TF-IDF -> Regresión Logística -> si la confianza >= umbral se da la respuesta, si no, fallback
```

- `corpus_upq.csv` tiene 3316 preguntas de ejemplo en 90 intenciones (columnas texto, intencion, respuesta). Hay una intención `fuera_de_tema` para lo que no tiene que ver con la UPQ.
- `preprocesamiento.py` pasa todo a minúsculas, quita acentos y signos y cambia abreviaturas y sinónimos (uni -> universidad, ofrecen -> tienen, etc.).
- El vectorizador junta TF-IDF de palabras (1-2 gramas) y de caracteres (2-5), los de caracteres ayudan con las faltas de ortografía.

Comparamos 3 modelos con la misma partición 80/20 y validación cruzada de 5:

| Modelo | Accuracy | F1 macro | F1 macro (CV) |
|---|---|---|---|
| Regresión Logística | 0.738 | 0.734 | 0.734 |
| SVM lineal | 0.738 | 0.735 | 0.743 |
| Naive Bayes | 0.673 | 0.662 | 0.651 |

El SVM sale un poquito mejor, pero escogimos Regresión Logística porque da probabilidades (`predict_proba`) y las necesitamos para el umbral del fallback y para las preguntas de seguimiento.

El umbral quedó en 0.40. Probamos entre 0.30 y 0.55 con los scripts de pruebas y con 0.40 salieron más aciertos en frases nuevas (34/36) sin perder en las trampas ni en seguimiento. Cuando no pasa el umbral el bot pide reformular, muestra botones con temas y da el conmutador (442) 101 90 00.

## Archivos

- `entrenamiento.ipynb` - notebook con todo el proceso, comparación y matrices de confusión
- `entrenar.py` - entrena el modelo final y guarda `modelo.pkl` y `vectorizador.pkl`
- `app.py` - la app de Streamlit
- `contexto.py` - para las preguntas de seguimiento
- `pruebas_trampa.py`, `pruebas_seguimiento.py`, `pruebas_generalizacion.py` - pruebas
- `incorporar_sin_respuesta.py` - mete al corpus las preguntas que el bot no supo
- `assets/` - imágenes (cardenal, mapa del campus, ruta C-42, marca de agua)
- `resultados/` - gráficas que genera el notebook
- `.bat` - para Windows

## Cómo correrlo

Se necesita Python 3.9 o más.

En Windows lo más fácil es dar doble clic en `setup_entorno.bat`, luego `entrenar.bat` y luego `iniciar_app.bat`. Para el notebook está `abrir_notebook.bat`.

O a mano:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python entrenar.py
streamlit run app.py
```

(en Mac/Linux es `source .venv/bin/activate`)

Si sale un error de versión de scikit-learn al abrir la app, hay que volver a correr `entrenar.py`.

## Pruebas

- `pruebas_trampa.py`: 73 preguntas difíciles (faltas, ruido, otras universidades, inglés, insultos...). Salen 72/73, la que falla es una pregunta con dos temas porque el modelo solo da una intención.
- `pruebas_seguimiento.py`: 40/40. Ej. después de preguntar por el transporte escolar, "¿y cuánto cuesta?" se entiende como costo del transporte.
- `pruebas_generalizacion.py`: sinónimos y lenguaje coloquial. Frases nuevas 34/36. También hicimos una prueba con 18 frases escritas después de ajustar todo y salieron 17/18, esa es la cifra más real porque las otras nos sirvieron para ajustar.

Las preguntas que caen en el fallback se guardan en `preguntas_sin_respuesta.csv`. Se le pone la intención correcta, se corre `incorporar_sin_respuesta.py` y luego `entrenar.py`.

## Limitaciones

- Como solo compara palabras, preguntas de otras universidades parecidas (ej. "¿dónde está la UAQ?") a veces las toma como de la UPQ.
- Preguntas muy cortas como "info" se confunden.
- Solo recuerda el último tema y no contesta dos temas en un mensaje.
- Los datos de reinscripción, costos, calendario y transporte son de septiembre-diciembre 2026 y hay que actualizarlos. Para estacionamiento, admisión, horarios, titulación, etc. el bot manda a upq.mx y al conmutador porque no encontramos datos oficiales.
- Las opiniones de Google Maps son de usuarios, no son información oficial.

## Fuentes

- https://www.upq.mx y el módulo de admisiones (sistemaintegral.upq.edu.mx)
- Documentos de la UPQ: preguntas frecuentes, calendario escolar 2026-2027, convocatorias de reinscripción y transporte escolar SD 2026 y rutas de transporte
- Redes oficiales de la UPQ (Facebook, YouTube) y publicaciones de noviembre 2026
- Lineamientos de becas de la UPQ (Gobierno de Querétaro)
- Directorio de ANUIES, Biblioteca UPQ (resieq.org) y portal de educación de Querétaro
- Notas de México Industry, La Lupa, El Financiero y Cluster Industrial
- Google Maps (opiniones, consultado el 28 nov 2026) y Moovit (rutas C-42 y C-64, no oficial)
