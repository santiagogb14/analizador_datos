# Funciones para generar gráficos y guardarlos como imágenes PNG.

"""Cada función valida la columna, dibuja el gráfico con título y nombres de
ejes, lo guarda en la carpeta graficos/ y devuelve la ruta del archivo."""

import logging
import os

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

import analisis

logger = logging.getLogger(__name__)

CARPETA_GRAFICOS = "graficos"


def _guardar_figura(fig, nombre_archivo):
    """Guarda la figura como PNG (crea la carpeta si no existe)."""
    os.makedirs(CARPETA_GRAFICOS, exist_ok=True)
    ruta = f"{CARPETA_GRAFICOS}/{nombre_archivo}.png"
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    logger.info("Grafico guardado: %s", ruta)
    return ruta


def _formato_miles(valor, _posicion):
    """Formatea un número con punto como separador de miles (1.234.567)."""
    return f"{valor:,.0f}".replace(",", ".")


def _serie_por_categoria(df, columna, columna_valor=None):
    """Calcula el valor de cada categoría, de mayor a menor.

    Si se indica columna_valor, suma esa columna numérica por categoría.
    Si no, cuenta la cantidad de registros de cada categoría.
    """
    analisis.validar_columna(df, columna)
    if columna_valor:
        analisis.validar_columna_numerica(df, columna_valor)
        serie = df.groupby(columna)[columna_valor].sum()
    else:
        serie = df[columna].value_counts()

    if serie.empty:
        raise ValueError(f"La columna no tiene valores: {columna}")
    return serie.sort_values(ascending=False)


def grafico_barras(df, columna, columna_valor=None, max_categorias=10):
    """Gráfico de barras por categoría.

    Muestra la cantidad de registros de cada categoría o, si se indica
    columna_valor, la suma de esa columna numérica.
    """
    serie = _serie_por_categoria(df, columna, columna_valor)
    serie = serie.head(max_categorias)
    nombre = f"barras_{analisis.nombre_seguro(columna)}"

    if columna_valor:
        titulo = f"Suma de {columna_valor} por {columna}"
        etiqueta_y = f"Suma de {columna_valor}"
        nombre += "_suma"
    else:
        titulo = f"Cantidad de registros por {columna}"
        etiqueta_y = "Cantidad de registros"

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(serie.index.astype(str), serie.values)
    ax.set_title(titulo)
    ax.set_xlabel(columna)
    ax.set_ylabel(etiqueta_y)
    ax.yaxis.set_major_formatter(FuncFormatter(_formato_miles))
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    return _guardar_figura(fig, nombre)


def histograma(df, columna, bins=20):
    """Histograma de una columna numérica."""
    analisis.validar_columna_numerica(df, columna)
    datos = df[columna].dropna()
    if datos.empty:
        raise ValueError(f"La columna no tiene valores: {columna}")

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(datos, bins=bins, edgecolor="black")
    ax.set_title(f"Distribución de {columna}")
    ax.set_xlabel(columna)
    ax.set_ylabel("Frecuencia")
    ax.xaxis.set_major_formatter(FuncFormatter(_formato_miles))

    nombre = f"histograma_{analisis.nombre_seguro(columna)}"
    return _guardar_figura(fig, nombre)


def grafico_torta(df, columna, columna_valor=None, max_categorias=6):
    """Gráfico de torta con el porcentaje de cada categoría.

    Usa la cantidad de registros o, si se indica columna_valor, la suma de
    esa columna numérica. Las categorías menores se agrupan en "Otros".
    """
    serie = _serie_por_categoria(df, columna, columna_valor)
    nombre = f"torta_{analisis.nombre_seguro(columna)}"

    if columna_valor:
        titulo = f"Porcentaje de {columna_valor} por {columna}"
        nombre += "_suma"
    else:
        titulo = f"Porcentaje de registros por {columna}"

    if len(serie) > max_categorias:
        otros = serie.iloc[max_categorias:].sum()
        serie = pd.concat(
            [serie.head(max_categorias), pd.Series({"Otros": otros})]
        )

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(
        serie.values,
        labels=serie.index.astype(str),
        autopct="%1.1f%%",
    )
    ax.set_title(titulo)
    return _guardar_figura(fig, nombre)