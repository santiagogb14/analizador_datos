# Funciones para armar y guardar el resumen de resultados (resumen.json).

"""El resumen es un diccionario que se va completando mientras el usuario
usa el programa y se escribe en un archivo JSON al salir."""

import json
import logging

logger = logging.getLogger(__name__)

def resumen_vacio():
    """Devuelve un resumen sin datos (antes de cargar un dataset)."""
    
    return {

    "dataset": None,
    "filas": 0,
    "columnas": [],
    "estadisticas": {},
    "graficos_generados": [],
    }

def crear_resumen (nombre_archivo, df):
    """Crea un resumen a traves de un dataset cargado"""

    resumen = resumen_vacio()
    resumen["dataset"] = nombre_archivo
    resumen["filas"] = len(df)
    resumen["columnas"] = [str(columna) for columna in df.columns]  
    return resumen

def actualizar_filas (resumen, df):
    """Actualiza la cantidad de filas en el resumen."""
    
    resumen["filas"] = len(df)  

def agregar_estadisticas(resumen, columna, estadisticas):
    """Guarda las estadísticas calculadas de una columna."""""
   
    resumen["estadisticas"][str(columna)] = estadisticas

def agregar_grafico(resumen, ruta):
    """Agrega la ruta de un gráfico generado (sin repetirla)."""
    
    if ruta not in resumen["graficos_generados"]:
        resumen["graficos_generados"].append(ruta)


def guardar_resumen(resumen, ruta):
    """Escribe el resumen en un archivo JSON."""
    
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(resumen, archivo, ensure_ascii=False, indent=4)
    logger.info("Resumen guardado: %s", ruta)


    
