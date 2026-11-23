"""Funciones para cargar, explorar, filtrar y transformar el dataset.

Este modulo solo calcula y devuelve resultados, no imprime nada en pantalla ni pide interacción al usuario.
Cuando algo sale mal lanza una excepción con un mensaje claro, y main.py se encarga de mostrarla y registrarla en el log."""

import csv 
import logging 
import os
import re

import pandas as pd

logger = logging.getLogger(__name__)

OPERACIONES = {"promedio": "mean", "suma": "sum"}

#------------------------------------------------------------------------------------------------------------------------------------------------#

# Carga del dataset 

#------------------------------------------------------------------------------------------------------------------------------------------------#

def _leer_csv (ruta, codificación):
   
    """ Lee un CSV detectando el separador (coma, punto y coma, etc)."""

    try:
        return pd.read_csv(
            ruta, sep=None, engine="python", encoding=codificación)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, csv.Error):
        raise ValueError ("El archivo esta vacío o es invalido")

def cargar_dataset (ruta):
    
        """ Carga un archivo CSV y devuelve un DataFrame.
        Lanza FileNotFoundError si el archivo no existe y ValueError si no es un CSV válido."""
   
        if not os.path.isfile(ruta):
            raise FileNotFoundError(f"No se encontró el archivo: {ruta}")
        if not ruta.lower().endswith(".csv"):
            raise ValueError(f"El archivo debe tener extensión .csv: {ruta}")

        try:
            df = _leer_csv(ruta, "utf-8-sig")
        except UnicodeDecodeError:
        # Muchos CSV argentinos vienen codificados en latin-1.
            df = _leer_csv(ruta, "latin-1")

        if df.empty:
            raise ValueError("El archivo no tiene datos.")

        logger.info(
        "Dataset cargado: %s (%d filas)", os.path.basename(ruta), len(df)
         )
        return df



#---------------------------------------------------------------------------
# Validaciones
# ---------------------------------------------------------------------------

def validar_columna(df, columna):
    """Lanza ValueError si la columna no existe en el DataFrame."""
    if columna not in df.columns:
        raise ValueError(f"Columna inexistente: {columna}")


def validar_columna_numerica(df, columna):
    """Lanza ValueError si la columna no existe o no es numérica."""
    validar_columna(df, columna)
    es_numerica = pd.api.types.is_numeric_dtype(df[columna])
    es_booleana = pd.api.types.is_bool_dtype(df[columna])
    if not es_numerica or es_booleana:
        raise ValueError(f"La columna no es numérica: {columna}")


def columnas_numericas(df):
    """Devuelve la lista de nombres de columnas numéricas."""
    return df.select_dtypes(include="number").columns.tolist()


def columnas_categoricas(df):
    """Devuelve la lista de nombres de columnas no numéricas."""
    return df.select_dtypes(exclude="number").columns.tolist()


def nombre_seguro(texto):
    """Convierte un texto en un nombre válido para usar en un archivo."""
    return re.sub(r"\W+", "_", str(texto)).strip("_").lower()


# ---------------------------------------------------------------------------
# Exploración y estadísticas
# ---------------------------------------------------------------------------
def resumen_columnas(df):
    """Devuelve una tabla con el tipo y los valores vacíos de cada columna."""
    return pd.DataFrame(
        {
            "tipo": df.dtypes.astype(str),
            "valores_vacios": df.isna().sum(),
        }
    )


def calcular_estadisticas(df, columna):
    """Calcula cantidad, promedio, mínimo, máximo y mediana de una columna.

    Devuelve un diccionario con los resultados.
    """
    validar_columna_numerica(df, columna)
    datos = df[columna].dropna()
    if datos.empty:
        raise ValueError(f"La columna no tiene valores: {columna}")

    estadisticas = {
        "cantidad": int(datos.count()),
        "promedio": round(float(datos.mean()), 2),
        "minimo": float(datos.min()),
        "maximo": float(datos.max()),
        "mediana": float(datos.median()),
    }
    logger.info("Estadisticas calculadas para la columna: %s", columna)
    return estadisticas


# ---------------------------------------------------------------------------
# Filtros
# ---------------------------------------------------------------------------
def filtrar(df, columna, valor):
    """Devuelve las filas donde la columna coincide con el valor.

    La comparación ignora mayúsculas, minúsculas y espacios sobrantes.
    """
    validar_columna(df, columna)
    buscado = valor.strip().lower()
    mascara = df[columna].astype(str).str.strip().str.lower() == buscado
    resultado = df[mascara]
    logger.info(
        "Filtro aplicado: %s = %s (%d filas)", columna, valor, len(resultado)
    )
    return resultado


# ---------------------------------------------------------------------------
# Mejoras opcionales
# ---------------------------------------------------------------------------
def top_n(df, columna, n=10):
    """Devuelve el top N de una columna.

    Si la columna es numérica, devuelve las N filas con los valores más
    altos. Si es de categorías, devuelve los N valores más frecuentes.
    """
    validar_columna(df, columna)
    if pd.api.types.is_numeric_dtype(df[columna]):
        return df.nlargest(n, columna)
    frecuencias = df[columna].value_counts().head(n)
    return frecuencias.rename_axis(columna).reset_index(name="cantidad")


def agrupar(df, columna_categoria, columna_numerica, operacion):
    """Calcula el promedio o la suma de una columna por categoría."""
    validar_columna(df, columna_categoria)
    validar_columna_numerica(df, columna_numerica)
    if operacion not in OPERACIONES:
        raise ValueError(f"Operación inválida: {operacion}")

    agrupado = df.groupby(columna_categoria)[columna_numerica]
    resultado = agrupado.agg(OPERACIONES[operacion])
    return resultado.sort_values(ascending=False).round(2).reset_index()


def limpiar_dataset(df):
    """Elimina filas completamente vacías y filas duplicadas.

    Devuelve una tupla: (DataFrame limpio, filas vacías, filas duplicadas).
    """
    sin_vacias = df.dropna(how="all")
    limpio = sin_vacias.drop_duplicates().reset_index(drop=True)
    vacias = len(df) - len(sin_vacias)
    duplicadas = len(sin_vacias) - len(limpio)
    logger.info(
        "Limpieza: %d filas vacias y %d duplicadas eliminadas",
        vacias,
        duplicadas,
    )
    return limpio, vacias, duplicadas


def exportar_csv(df, ruta):
    """Guarda un DataFrame en un archivo CSV, creando la carpeta si falta."""
    carpeta = os.path.dirname(ruta)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
    df.to_csv(ruta, index=False, encoding="utf-8")
    logger.info("CSV exportado: %s (%d filas)", ruta, len(df))
