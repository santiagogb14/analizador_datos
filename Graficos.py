# Funciones para generar gráficos y guardarlos como imágenes PNG.

"""Cada función valida la columna, dibuja el gráfico con título y nombres de
ejes, lo guarda en la carpeta graficos/ y devuelve la ruta del archivo."""

import logging


import logging
import os

import matplotlib.pyplot as plt
import pandas as pd

import analisis

logger = logging.getLogger(__name__)

CARPETA_GRAFICOS = "graficos"

def _guardar_figura(fig, nombre_archivo):
    
    """Guarda la figura como PNG y crea la carpeta si no existe."""
    
    os.makedirs(CARPETA_GRAFICOS, exist_ok=True)

    ruta = f"{CARPETA_GRAFICOS}/{nombre_archivo}.png"
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)  

    plt.close(fig)  
    logger.info("Gráfico guardado: %s", ruta)

    return ruta

def grafico_barras(df, columna, max_categorias = 10):
    
    """Genera gráfico de barras con la cantidad de registros por categoría.""" 

    analisis.validar_columna(df, columna)
    conteo = df[columna].value_counts().head(max_categorias)
    if conteo.empty:
        raise ValueError(f"La columna no tiene valores: {columna}")

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(conteo.index.astype(str), conteo.values)
    ax.set_title(f"Cantidad de registros por {columna}")
    ax.set_xlabel(columna)
    ax.set_ylabel("Cantidad de registros")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    nombre = f"barras_{analisis.nombre_seguro(columna)}"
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

    nombre = f"histograma_{analisis.nombre_seguro(columna)}"
    return _guardar_figura(fig, nombre)

def grafico_torta(df, columna, max_categorias=6):
    """Gráfico de torta con el porcentaje de registros por categoría.

    Las categorías menos frecuentes se agrupan en "Otros".
    """
    analisis.validar_columna(df, columna)
    conteo = df[columna].value_counts()
    if conteo.empty:
        raise ValueError(f"La columna no tiene valores: {columna}")

    if len(conteo) > max_categorias:
        otros = conteo.iloc[max_categorias:].sum()
        conteo = pd.concat(
            [conteo.head(max_categorias), pd.Series({"Otros": otros})])


    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(
        conteo.values,
        labels=conteo.index.astype(str),
        autopct="%1.1f%%",
    )
    ax.set_title(f"Porcentaje de registros por {columna}")

    nombre = f"torta_{analisis.nombre_seguro(columna)}"
    return _guardar_figura(fig, nombre)