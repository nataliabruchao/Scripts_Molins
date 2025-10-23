import os
import fitz  
import time
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from helper_excepciones import *
from helper_main import *
from helper_logs import *

def texto_coordenadas(result):
    """
    Genera un texto descriptivo a partir de un resultado OCR, incluyendo párrafos, cabeceras, pies de página, tablas y figuras con sus coordenadas calculadas.

    Args:
        result (dict): Diccionario que contiene la salida del OCR.

    Returns:
        tuple:
            - str: Descripción del documento con encabezados, pies de página, párrafos, tablas y figuras.
            - list: Lista de textos organizados por página.
    """
    try:
        parrafos = []
        cabeceras_pag = []
        pie_pag = []

        if result.get("paragraphs"):
            for parrafo in result["paragraphs"]:
                contenido = parrafo.get("content", "")
                region_limite = parrafo.get("boundingRegions", [])

                for region in region_limite:
                    num_pag = region.get("pageNumber", "")
                    poligono = region.get("polygon", [])

                    puntos = [(poligono[i], poligono[i + 1]) for i in range(0, len(poligono), 2)]
                    punto_centro = (
                        round(sum(x for x, y in puntos) / len(puntos), 2),
                        round(sum(y for x, y in puntos) / len(puntos), 2)
                    )

                    parrafos.append(
                        (num_pag, f'[Texto] Pag: {num_pag}, Coordenadas: {punto_centro}, Contenido: "{contenido}"')
                    )

                    if parrafo.get("role") == "pageHeader":
                        cabeceras_pag.append(parrafos[-1])
                    elif parrafo.get("role") == "pageFooter":
                        pie_pag.append(parrafos[-1])

        # Tablas
        tablas = []
        if result.get("tables"):
            for tabla in result["tables"]:
                filas = [[] for _ in range(tabla["rowCount"])]
                for celda in tabla["cells"]:
                    indice_fila = celda.get("rowIndex", 0)
                    indice_col = celda.get("columnIndex", 0)
                    contenido = celda.get("content", "")

                    while len(filas[indice_fila]) <= indice_col:
                        filas[indice_fila].append("")
                    filas[indice_fila][indice_col] = contenido

                region_limite = tabla.get("boundingRegions", [])
                for region in region_limite:
                    num_pag = region.get("pageNumber", "")
                    poligono = region.get("polygon", [])
                    puntos = [(poligono[i], poligono[i + 1]) for i in range(0, len(poligono), 2)]
                    punto_centro = (
                        round(sum(x for x, y in puntos) / len(puntos), 2),
                        round(sum(y for x, y in puntos) / len(puntos), 2)
                    )

                    texto_tabla = f"[Tabla] Pag: {num_pag}, Coordenadas: {punto_centro}.\n"
                    texto_tabla += "   Contenido de la tabla:\n"
                    for fila in filas:
                        texto_tabla += f"| {' | '.join(fila)} |\n"

                    tablas.append((num_pag, texto_tabla))

        # Figuras
        figuras = []
        if result.get("figures"):
            for figura in result["figures"]:
                region_limite = figura.get("boundingRegions", [])
                punto_centro = (0, 0)
                num_pag = ""
                if region_limite:
                    region = region_limite[0]
                    num_pag = region.get("pageNumber", "")
                    poligono = region.get("polygon", [])
                    puntos = [(poligono[i], poligono[i + 1]) for i in range(0, len(poligono), 2)]
                    punto_centro = (
                        round(sum(x for x, y in puntos) / len(puntos), 2),
                        round(sum(y for x, y in puntos) / len(puntos), 2)
                    )

                texto_figura = f"[Figura] Pag: {num_pag}, Coordenadas: {punto_centro}.\n"
                texto_figura += "   Contenido de la figura:\n"
                for ruta_elem in figura.get("elements", []):
                    partes = ruta_elem.split("/")
                    if len(partes) == 3:
                        categoria = partes[1]
                        idx_str = partes[2]
                        if idx_str.isdigit():
                            idx = int(idx_str)
                            if categoria == "paragraphs":
                                contenido_referenciado = result["paragraphs"][idx].get("content", "")
                                texto_figura += f'   - [Texto Referenciado]: "{contenido_referenciado}"\n'
                            elif categoria == "tables":
                                datos_tabla = tablas[idx][1]
                                texto_figura += f"   - [Tabla Referenciada]:\n {datos_tabla}"
                figuras.append((num_pag, texto_figura))

        texto_prompt = "Datos del OCR:\n"
        paginas_texto = [""] * len(result.get("pages", []))

        for pagina in result.get("pages", []):
            num_pag = pagina.get("pageNumber", [])
            paginas_texto[num_pag - 1] += f"Contenido página {num_pag}:\n"

        # Agregar encabezados
        for cabecera in cabeceras_pag:
            pag_idx = cabecera[0] - 1
            paginas_texto[pag_idx] += cabecera[1] + "\n"

        # Agregar secciones en el orden correcto
        for seccion in result.get("sections", []):
            elementos = seccion.get("elements", [])
            for ruta_elem in elementos:
                partes = ruta_elem.split("/")
                if len(partes) == 3:
                    categoria = partes[1]
                    idx_str = partes[2]
                    if idx_str.isdigit():
                        idx = int(idx_str)
                        pag_idx = None
                        contenido = None
                        if categoria == "paragraphs" and 0 <= idx < len(parrafos):
                            pag_idx, contenido = parrafos[idx]
                        elif categoria == "tables" and 0 <= idx < len(tablas):
                            pag_idx, contenido = tablas[idx]
                        elif categoria == "figures" and 0 <= idx < len(figuras):
                            pag_idx, contenido = figuras[idx]

                        if pag_idx is not None:
                            paginas_texto[pag_idx - 1] += contenido + "\n"

        # Agregar pies de página
        for pie in pie_pag:
            pag_idx = pie[0] - 1
            paginas_texto[pag_idx] += pie[1] + "\n"

        # Unir todo en el orden correcto
        texto_final = texto_prompt + "\n".join(paginas_texto)
        return texto_final, paginas_texto

    except Exception as e:
        mensaje_error = f"Error en la función texto_coordenadas: {str(e)}"
        return mensaje_error, []


def ocr_from_pdf(ruta_pdf,config):
    """Extrae el texto de un archivo PDF completo utilizando Azure Document Intelligence."""

    endpoint = config.AZURE_OCR_ENDPOINT
    api_key = config.AZURE_OCR_KEY

    # Crear cliente de Document Intelligence
    cliente = DocumentIntelligenceClient(endpoint, AzureKeyCredential(api_key))
    try:
        with open(ruta_pdf, "rb") as archivo_pdf:
            pdf_bytes = archivo_pdf.read()
        poller = cliente.begin_analyze_document("prebuilt-layout", pdf_bytes)
        resultado = poller.result()
        return resultado
    except Exception as e:
        raise ErrorLlamadaOCRAPI(endpoint)
    

def procesamiento_pdf_con_ocr(ruta_pdf, csv_ocr_archivo,config):
    """
    Procesa el PDF utilizando OCR, y ya no se necesita verificar si existe el archivo o está protegido,
    ya que esas verificaciones se hacen en preprocess_pdf.
    
    Args:
        pdf_path (str): Ruta al archivo PDF.
    
    Raises:
        PDFProcessingError: Si hay un error durante el procesamiento del PDF.
        FileAlreadyExistsError: Si el archivo ya existe.
    """
    try:
        dir_pdf = os.path.dirname(ruta_pdf)  
        nombrearchivo = os.path.basename(ruta_pdf)
        nombre_txt = os.path.splitext(nombrearchivo)[0] + ".txt"
        ruta_txt = os.path.join(dir_pdf, nombre_txt)

        # Verificar si el archivo ya existe para evitar procesarlo de nuevo
        if os.path.exists(ruta_txt):
            print( "El archivo .txt ya existe para este pdf. Saltando procesamiento OCR.")
            return ruta_txt

        doc = fitz.open(ruta_pdf)
        num_pags = len(doc)

        todo_texto = ""
        print(f"Procesando PDF con OCR: {nombrearchivo}")
        tiempo_inicio = time.time()
        resultado = ocr_from_pdf(ruta_pdf,config)
        id_modelo = getattr(resultado, "model_id", "")  
        tiempo_fin = time.time()
        tiempo_transcurrido = round(tiempo_fin - tiempo_inicio, 2)

        if resultado:
            texto, _ = texto_coordenadas(resultado)
            todo_texto += texto + "\n\n"

        escribir_archivo_txt(ruta_txt, todo_texto)

        registrar_extraccion_ocr(
            archivo=nombrearchivo,
            texto_extraido=todo_texto,
            id_modelo=id_modelo,
            num_paginas=num_pags,
            tiempo_transcurrido=tiempo_transcurrido,
            csv_ocr_archivo=csv_ocr_archivo
        )

        print(f"OCR Procesado -> {nombre_txt} y guardado en CSV.")

        # Retornar la ruta del archivo .txt generado
        return ruta_txt

    except Exception as e:
        raise ErrorProcesamientoOCR(ruta_pdf)
