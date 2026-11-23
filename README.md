# Parcial2AnalizadordeDatos - Santiago Cagigas
Analizador de datos por consola. Este programa sirve para explorar datasets cargados por el usuario, calcular estadísticas básicas y comunicar resultados con gráficos, a traves del mismo


Instrucciones para ejecutar el programa:

1. Descomprimí analizador_datos.zip y abrí una terminal dentro de esa carpeta. En Windows podés hacer clic derecho en la carpeta y seleccionar "Abrir en Terminal".

2. Ingresar: cd ruta/a/analizador_datos.
El programa busca data/ y guarda graficos/ relativos a donde lo ejecutás. Si lo corrés desde otra carpeta, no va a encontrar el CSV.

3. Crear el entorno virtual e instalar las librerías

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

4. Ejecutar

python main.py


# Dataset - Turismo receptivo
Viajes mensuales de turistas no residentes, por medio de transporte y país de origen. Tiene 5.400 filas (de 2010-01 a 2026-08) y 5 columnas. La columna observaciones tiene 4.860 valores vacíos, y los 540 que sí tienen dicen "Dato provisorio" (enero 2025 en adelante). Sin duplicados ni filas vacías.

Consta de 5 columnas:

-Indice de tiempo: Indice de tiempo mensual 

-Medio de transporte: Tipo de transporte utilizado por los turistas no residentes que visitaron Argentina. Incluye todos los medios aéreos, terrestres y marítimos/fluviales del país 

-Pais de origen: País o agrupamiento de países de origen de los turistas no residentes. Incluye las categorías: Bolivia, Brasil, Chile, Paraguay, Uruguay, EE.UU. y Canadá, Resto de América, Europa y Resto del mundo 

-Viajes de turistas no residentes: Viajes de turistas no residentes que visitaron Argentina 

-Observaciones

Conclusiones:

Estadísticas de viajes_de_turistas_no_residentes (opción 3): promedio 18.148, mediana 9.184, mínimo 0 y máximo 213.862. Cada fila es un mes de un medio y un país, no un año completo.

1) Brasil es el principal país emisor. Suma 19,2 millones de viajes (19,6% del total), seguido por Chile (16,2%), Europa (13,7%) y Uruguay (13,2%). Resto del mundo y Bolivia son los que menos aportan. Salió de la opción 7 (agrupar por pais_origen, suma).

2) Dominan el transporte terrestre y el aéreo. El terrestre concentra el 44,6% de los viajes, el aéreo el 40,3% y el fluvial/marítimo solo el 15,1%. Salió de la opción 7 (agrupar por medio_de_transporte, suma).

3) El turismo es muy estacional. En 2010-2019, el promedio mensual fue de unos 785.000 viajes en enero y 398.000 en junio, casi el doble. Diciembre, enero y febrero son los meses más fuertes. Además, el top 10 de filas (opción 6) son todos febreros de turistas chilenos por vía terrestre, con un pico de 213.862 en febrero de 2015.

4) El mercado terrestre pierde peso frente al aéreo. El peso del transporte aéreo subió de 37,7% en 2023 a 45,2% en 2025, mientras que el terrestre bajó de 46,4% a 39,3%, en un contexto de caída de los visitantes de Chile y Uruguay.

# Link: https://data-turismo.jefatura.gob.ar/dataset/turismo-internacional-total-pais

Mejoras opcionales incluidas gráfico de torta, Top 10, agrupar por categoría con promedio o suma, limpieza de vacíos y duplicados, y exportar el filtrado a CSV.

Graficos:

![alt text](graficos/barras_medio_de_transporte_suma.png)

![alt text](graficos/barras_medio_de_transporte_suma.png)

![alt text](graficos/torta_medio_de_transporte_suma.png)

![alt text](graficos/torta_pais_origen_suma.png)