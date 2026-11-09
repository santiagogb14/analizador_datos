### Analizador de datos por consola.
Este modulo contiene el menú y la interacción con el usuario; el trabajo se realiza de fondo en los modulos analisis.py, graficos.py y resumen.py
###

import logging 
import os

import analisis
import graficos
import resumen

CARPETA_DATOS = "data"
CARPETA_EXPORTADOS = "exportados"
ARCHIVO_POR_DEFECTO = "dataset.csv"
ARCHIVO_LOG = "analisis.log"
ARCHIVO_RESUMEN = "resumen.json"
MAX_FILAS_MOSTRADAS = 20
OPCION_SALIR = "6"

# Tipo de gráfico: (descripción, función)
TIPOS_GRAFICO = {
  "1": ("Barras (registros por categoría)", graficos.grafico_barras, False), 
  "2": ("Histograma (columna numerica)", graficos.histograma, True),
  "3": ("Torta (mejora)", graficos.grafico_torta, False),
}


#------------------------------------------------------------------------------------------------------------------------------------------------#

# Utilidades de entrada y salida ###

def configurar_logs():
  """Configura el registro de eventos en analisis.log."""
  logging.basicConfig(
    filename=ARCHIVO_LOG, 
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
  )

def pedir_columna(mensaje, disponibles):
    """Muestra las columnas disponibles y pide al usuario que elija una."""
    print(f"Columnas disponibles: {', '.join(map(str, disponibles))}")
    return input(mensaje).strip()
 
 
def mostrar_tabla(df):
    """Muestra un DataFrame, limitando la cantidad de filas."""
    print(df.head(MAX_FILAS_MOSTRADAS).to_string())
    if len(df) > MAX_FILAS_MOSTRADAS:
        print(f"(se muestran las primeras {MAX_FILAS_MOSTRADAS} filas)")
 
