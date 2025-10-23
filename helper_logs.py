import os
import csv
from datetime import datetime


def obtener_costes_ia(model_name: str) -> dict:
    """
    Retorna los costes por token (input, cache_input, output) para cada modelo.
    Ajusta los valores o añade más modelos según tu caso de uso.
    """
    if model_name == "gpt-4o-2024-08-06":
        return {
            "input": 0.0000026174,
            "cache_input": 0.0000013088,
            "output": 0.0000104698
        }
    elif model_name == "gpt-4o-mini":
        return {
            "input": 0.0000001428,
            "cache_input": 0.0000000714,
            "output": 0.0000005711
        }
    else:
        # Si el modelo no está en la tabla, retornamos 0
        return {
            "input": 0.0,
            "cache_input": 0.0,
            "output": 0.0
        }
    
def obtener_costes_ocr()-> dict:
    """
    Retorna los costes por página.
    Ajusta los valores o añade más modelos según tu caso de uso.
    """
    return {
        "precioPorPagina" :0.009597
    }
    

def registrar_extraccion_ocr(
    archivo: str,
    texto_extraido: str,
    id_modelo: str,
    num_paginas: int,
    tiempo_transcurrido: float,
    csv_ocr_archivo: str
    ):
    """
    Registra en un fichero CSV la información de cada extracción OCR,
    incluyendo cálculo de costes y marca de tiempo.
    """
    # Obtener costos
    costes_ocr = obtener_costes_ocr()
    precio_por_pagina = costes_ocr["precioPorPagina"]
    precio_total = num_paginas * precio_por_pagina

    # Convertir precios a formato con coma como separador decimal
    precio_por_pag_str = f"{precio_por_pagina:.10f}".replace(".", ",")
    precio_total_str = f"{precio_total:.10f}".replace(".", ",")
    tiempo_transcurrido_str = f"{tiempo_transcurrido:.2f}".replace(".", ",")

    # Verificar si el archivo CSV ya existe
    archivo_existe = os.path.isfile(csv_ocr_archivo)

    with open(csv_ocr_archivo, "a", newline="", encoding="utf-8") as archivocsv:
        campos = [
            "nombre_archivo",
            "extraccion_OCR",
            "modelo_OCR",
            "extraccion_paginas",
            "precio (€/pag)",
            "precio_total (€)",
            "tiempo_transcurrido",
            "FechaHora"
        ]
        writer = csv.DictWriter(archivocsv, fieldnames=campos)
        
        if not archivo_existe:
            writer.writeheader()
        
        writer.writerow({
            "nombre_archivo": archivo,
            "extraccion_OCR": texto_extraido.replace("\n", " "),
            "modelo_OCR": id_modelo,
            "extraccion_paginas": num_paginas,
            "precio (€/pag)": precio_por_pag_str,
            "precio_total (€)": precio_total_str,
            "tiempo_transcurrido": tiempo_transcurrido_str,
            "FechaHora": datetime.now().isoformat()
        })


def registrar_llamada_gpt(
    prompt: str,
    completion: str,
    tokens_entrada: int,
    tokens_salida: int,
    nombrearchivo: str,
    nombre_modelo: str,
    tiempo_transcurrido: float,
    tipoDocumento : str,
    nombreProceso : str,
    csv_ai_archivo: str
):
    """
    Registra en un fichero CSV la información de cada llamada a GPT,
    incluyendo los nuevos campos solicitados.
    """
    # Calcula costes
    costes_gpt = obtener_costes_ia(nombre_modelo)
   
    coste_entrada = tokens_entrada * costes_gpt["input"]
    coste_salida = tokens_salida * costes_gpt["output"]
   
    total_tokens = tokens_entrada + tokens_salida
    cost_total = coste_entrada + coste_salida
 
    coste_entrada_str = f"{coste_entrada:.10f}".replace(".", ",")
    coste_salida_str = f"{coste_salida:.10f}".replace(".", ",")
    coste_total_str = f"{cost_total:.10f}".replace(".", ",")
    tiempo_transcurrido_str = f"{tiempo_transcurrido:.2f}".replace(".", ",")
    fecha, hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S").split()
 
    archivo_existe = os.path.isfile(csv_ai_archivo)
 
    with open(csv_ai_archivo, "a", newline="", encoding="utf-8") as archivocsv:
 
        campos = [
            "Tipo Documento",
            "Fecha",
            "Hora",
            "Prompt",
            "Response",
            "Total Tokens",
            "Prompt Tokens",
            "Completion Tokens",
            "Modelo",
            "Proceso",
            "CosteEntrada",
            "CosteSalida",
            "CosteTotal",
            "TiempoTranscurrido",
            "NombreArchivo"
        ]
        writer = csv.DictWriter(archivocsv, fieldnames=campos)
        if not archivo_existe:
            writer.writeheader()
        writer.writerow({
            "Tipo Documento" : tipoDocumento,
            "Fecha" : fecha,
            "Hora" : hora,
            "Prompt": prompt,
            "Response": completion,
            "Total Tokens" : total_tokens, 
            "Prompt Tokens" : tokens_entrada,
            "Completion Tokens": tokens_salida,
            "Modelo": nombre_modelo,
            "Proceso" : nombreProceso,
            "CosteEntrada": coste_entrada_str,
            "CosteSalida" : coste_salida_str,
            "CosteTotal" : coste_total_str,
            "TiempoTranscurrido": tiempo_transcurrido_str,
            "NombreArchivo": nombrearchivo
        })
 