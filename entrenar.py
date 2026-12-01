# entrena el modelo final con todo el corpus
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion

from preprocesamiento import limpiar_texto

BASE = Path(__file__).resolve().parent
SEMILLA = 42


def crear_vectorizador():
    return FeatureUnion([
        ("palabras", TfidfVectorizer(preprocessor=limpiar_texto, ngram_range=(1, 2), sublinear_tf=True)),
        ("caracteres", TfidfVectorizer(preprocessor=limpiar_texto, analyzer="char_wb",
                                       ngram_range=(2, 5), sublinear_tf=True)),
    ])


def main():
    df = pd.read_csv(BASE / "corpus_upq.csv", encoding="utf-8-sig")
    print("filas:", len(df), " intenciones:", df["intencion"].nunique())

    vectorizador = crear_vectorizador()
    X = vectorizador.fit_transform(df["texto"])
    modelo = LogisticRegression(C=20, max_iter=3000, random_state=SEMILLA).fit(X, df["intencion"])

    joblib.dump(modelo, BASE / "modelo.pkl")
    joblib.dump(vectorizador, BASE / "vectorizador.pkl")
    print("listo, se guardaron los pkl")


if __name__ == "__main__":
    main()
