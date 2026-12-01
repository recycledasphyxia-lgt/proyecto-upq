# pasa al corpus las preguntas del log que ya tienen intencion_correcta
import csv
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
LOG = BASE / "preguntas_sin_respuesta.csv"
CORPUS = BASE / "corpus_upq.csv"
HECHAS = BASE / "preguntas_incorporadas.csv"


def main():
    if not LOG.exists():
        print("no hay preguntas_sin_respuesta.csv")
        return
    filas = list(csv.DictReader(open(LOG, encoding="utf-8-sig", newline="")))
    corpus = list(csv.reader(open(CORPUS, encoding="utf-8-sig", newline="")))
    cabecera, datos = corpus[0], corpus[1:]
    respuestas = {}
    for texto, intencion, respuesta in datos:
        respuestas.setdefault(intencion, respuesta)
    existentes = {t.lower() for t, _, _ in datos}
    nuevas, pendientes, hechas = 0, [], []
    for f in filas:
        intencion = (f.get("intencion_correcta") or "").strip()
        if not intencion:
            pendientes.append(f)
            continue
        if intencion not in respuestas:
            print("no existe la intencion", intencion, "->", f["pregunta"])
            pendientes.append(f)
            continue
        if f["pregunta"].lower() not in existentes:
            datos.append([f["pregunta"], intencion, respuestas[intencion]])
            existentes.add(f["pregunta"].lower())
            nuevas += 1
        hechas.append(f)
    orden = list(dict.fromkeys(i for _, i, _ in datos))
    salida = [r for i in orden for r in datos if r[1] == i]
    csv.writer(open(CORPUS, "w", encoding="utf-8-sig", newline="")).writerows([cabecera] + salida)
    campos = ["fecha", "pregunta", "intencion_probable", "confianza", "intencion_correcta"]
    if hechas:
        nuevo = not HECHAS.exists()
        with open(HECHAS, "a", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=campos)
            if nuevo:
                w.writeheader()
            w.writerows(hechas)
    with open(LOG, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(pendientes)
    print("agregadas:", nuevas, "| pendientes:", len(pendientes))
    print("falta correr entrenar.py")


if __name__ == "__main__":
    sys.exit(main())
