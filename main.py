# Analizador de datos por consola.
""" Este modulo contiene el menú y la interacción con el usuario;
el trabajo se realiza de fondo en los modulos analisis.py, graficos.py y resumen.py"""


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
OPCION_SALIR = "0"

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
 
# ---------------------------------------------------------------------------
# Opciones del menú (versión básica)
# ---------------------------------------------------------------------------
def opcion_cargar(estado):
    """Opción 1: carga el CSV y muestra filas y columnas."""
    nombre = input(
        f"Archivo CSV dentro de {CARPETA_DATOS}/ "
        f"(Enter para {ARCHIVO_POR_DEFECTO}): "
    ).strip()
    nombre = nombre or ARCHIVO_POR_DEFECTO
 
    df = analisis.cargar_dataset(os.path.join(CARPETA_DATOS, nombre))
    estado["df"] = df
    estado["resumen"] = resumen.crear_resumen(nombre, df)
    print(f"Dataset cargado: {len(df)} filas y {len(df.columns)} columnas.")
 
 
def opcion_info(estado):
    """Opción 2: primeras filas, tipos de columnas y valores vacíos."""
    df = estado["df"]
    print("\nPrimeras filas:")
    print(df.head().to_string())
    print("\nColumnas, tipos y valores vacíos:")
    print(analisis.resumen_columnas(df).to_string())
 
 
def opcion_estadisticas(estado):
    """Opción 3: estadísticas de una columna numérica."""
    df = estado["df"]
    columna = pedir_columna(
        "Columna numérica: ", analisis.columnas_numericas(df)
    )
    estadisticas = analisis.calcular_estadisticas(df, columna)
    resumen.agregar_estadisticas(estado["resumen"], columna, estadisticas)
 
    print(f"\nEstadísticas de '{columna}':")
    for nombre, valor in estadisticas.items():
        print(f"  {nombre}: {valor}")
 
 
def opcion_filtrar(estado):
    """Opción 4: filtra por una columna de categorías y un valor."""
    df = estado["df"]
    columna = pedir_columna(
        "Columna de categorías: ", analisis.columnas_categoricas(df)
    )
    valor = input("Valor a buscar: ")
    resultado = analisis.filtrar(df, columna, valor)
 
    print(f"\nFilas que coinciden: {len(resultado)}")
    if resultado.empty:
        return
    mostrar_tabla(resultado)
    ofrecer_exportar(resultado, columna, valor)
 
 
def opcion_graficos(estado):
    """Opción 5: genera un gráfico y lo guarda como PNG."""
    df = estado["df"]
    print("\nTipos de gráfico:")
    for clave, (descripcion, _, _, _) in TIPOS_GRAFICO.items():
        print(f"  {clave}. {descripcion}")
    tipo = input("Elegí el tipo de gráfico: ").strip()

    if tipo not in TIPOS_GRAFICO:
        raise ValueError(f"Tipo de gráfico inválido: {tipo}")
    _, funcion, usa_numerica, suma_valores = TIPOS_GRAFICO[tipo]

    if usa_numerica:
        disponibles = analisis.columnas_numericas(df)
    else:
        disponibles = analisis.columnas_categoricas(df)
    columna = pedir_columna("Columna: ", disponibles)

    if suma_valores:
        # Enter vacío = contar registros; con columna = sumar sus valores.
        columna_valor = pedir_columna(
            "Columna numérica a sumar (Enter para contar registros): ",
            analisis.columnas_numericas(df),
        )
        ruta = funcion(df, columna, columna_valor or None)
    else:
        ruta = funcion(df, columna)

    resumen.agregar_grafico(estado["resumen"], ruta)
    print(f"Gráfico guardado en {ruta}")
 
 
def opcion_salir(estado):
    """Opción 0: guarda resumen.json y finaliza."""
    try:
        resumen.guardar_resumen(estado["resumen"], ARCHIVO_RESUMEN)
        print(f"Resumen guardado en {ARCHIVO_RESUMEN}.")
    except OSError as error:
        print(f"No se pudo guardar el resumen: {error}")
        logging.error("No se pudo guardar el resumen: %s", error)
    print("¡Hasta pronto!")
 
 
# -------------------------------------------------------------------------------------
# Mejoras opcionales
#-------------------------------------------------------------------------------------

"""Elimina filas vacias y duplicadas (solo en memoria)."""

def opcion_limpiar(estado):
  
  limpio, vacías, duplicadas = analisis.limpiar_dataset (estado["df"])
  
  estado["df"] = limpio
  
  resumen.actualizar_filas(estado["resumen"],limpio)
  
  print(f"Filas vacías eliminadas: {vacías}")
  print(f"Filas duplicadas eliminadas:{duplicadas}")
  print(f"El dataset ahora tiene {len(limpio)} filas.")

"""Top 10 de  una columna (valores mas altos o mas frecuentes)."""

def opcion_top(estado):

    df = estado["df"]
    columna = pedir_columna("Columna: ", list(df.columns))
    print(f"\nTop 10 de '{columna}':")
    print(analisis.top_n(df, columna).to_string(index=False))
"""Ofrece guardar el resultado de un filtro en un nuevo CSV."""

def ofrecer_exportar(resultado, columna, valor):
  respuesta = input ("¿Guardar el resultado en un CSV? (s/n): ")
  if respuesta.strip().lower()  != "s":
    return
    nombre = (

f"Filtrado_{analisis.nombre_seguro(columna)}_"
      f"{analisis.nombre_seguro(valor)}.csv"
    )
    ruta = os.path.join(CARPETA_EXPORTADOS, nombre)
    analisis.exportar_csv(resultado, ruta)
    print(f"Resultado guardado en {ruta}")

def opcion_agrupar(estado):
    """Mejora: promedio o suma de una columna numérica por categoría."""
    df = estado["df"]
    categoria = pedir_columna(
        "Columna de categorías: ", analisis.columnas_categoricas(df)
    )
    numerica = pedir_columna(
        "Columna numérica: ", analisis.columnas_numericas(df)
    )
    operacion = input("Operación (promedio/suma): ").strip().lower()

    resultado = analisis.agrupar(df, categoria, numerica, operacion)
    print(f"\n{operacion.capitalize()} de '{numerica}' por '{categoria}':")
    mostrar_tabla(resultado)    

# ---------------------------------------------------------------------------
# Menú principal
# ---------------------------------------------------------------------------

# Texto del menú, función, ¿necesita el dataset cargado?

ACCIONES = {
    "1": ("Cargar dataset", opcion_cargar, False),
    "2": ("Ver información general", opcion_info, True),
    "3": ("Estadísticas de una columna", opcion_estadisticas, True),
    "4": ("Filtrar datos", opcion_filtrar, True),
    "5": ("Generar gráficos", opcion_graficos, True),
    "6": ("Top 10 de una columna", opcion_top, True),
    "7": ("Agrupar (promedio o suma por categoría)", opcion_agrupar, True),
    "8": ("Limpiar datos (vacíos y duplicados)", opcion_limpiar, True),
    "0": ("Salir", opcion_salir, False),
}


def mostrar_menu():
    """Imprime el menú de opciones."""
    print("\n=== ANALIZADOR DE DATOS ===")
    for clave, (texto, _, _) in ACCIONES.items():
        print(f"{clave}. {texto}")


def ejecutar_opcion(opcion, estado):
    """Ejecuta una opción del menú manejando los errores esperados."""
    _, accion, requiere_dataset = ACCIONES[opcion]
    try:
        if requiere_dataset and estado["df"] is None:
            raise ValueError("Primero cargá el dataset (opción 1)")
        accion(estado)
    except (ValueError, OSError) as error:
        print(f"Error: {error}")
        logging.error("%s", error)
    except Exception as error:  # Red de seguridad: el menú no se cierra.
        print(f"Ocurrió un error inesperado: {error}")
        logging.error("Error inesperado: %s", error)


def main():
    """Muestra el menú en un bucle hasta que el usuario elige Salir."""
    configurar_logs()
    estado = {"df": None, "resumen": resumen.resumen_vacio()}

    while True:
        mostrar_menu()
        opcion = input("Elegí una opción: ").strip()

        if opcion == OPCION_SALIR:
            opcion_salir(estado)
            break
        if opcion not in ACCIONES:
            print("Opción inválida. Elegí un número del menú.")
            logging.error("Opcion de menu invalida: %s", opcion)
            continue
        ejecutar_opcion(opcion, estado)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma interrumpido.")
