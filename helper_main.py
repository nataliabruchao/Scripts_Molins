import os
from pypdf import PdfReader
import win32com.client as win32
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from helper_excepciones import *
import glob
import openpyxl
import json
import re
import unicodedata
from difflib import SequenceMatcher
from datetime import datetime
from typing import Optional


def leer_archivo_txt(ruta_archivo):
    """Lee el contenido de un archivo de texto y lo devuelve como string."""
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            texto = archivo.read()
        return texto
    except ArchivoNoEncontradoError:
        # Lanza la excepción personalizada si el archivo no se encuentra
        raise ArchivoNoEncontradoError()
    except Exception as e:
        # Lanza la excepción personalizada si ocurre cualquier otro error al leer
        raise ErrorLecturaArchivo(ruta_archivo) from e


def escribir_archivo_txt(ruta_archivo, texto):
    """Escribe el contenido en un archivo de texto."""
    try:
        with open(ruta_archivo, "w", encoding="utf-8") as file:
            file.write(texto)
        return True
    except Exception as e:
        raise ErrorEscrituraArchivo() from e


def es_pdf_protegido(ruta_pdf):
    try:
        lector = PdfReader(ruta_pdf)
        try:
            # Intentar leer la primera página para verificar acceso
            if lector.pages:
                lector.pages[0].extract_text()
                return False  # Si se puede leer algo, no está protegido
        except:
            return True  # Si falla el intento, el PDF está protegido
    except Exception as e:
        raise ErrorAbrirPDF(e)


def preprocesamiento_pdf(ruta_pdf):

    if es_pdf_protegido(ruta_pdf):
        raise PDFProtegidoError()


def filtrado_mails(ruta_archivo):
    """
    CMES en formato texto adjunto en el email, los válidos son Bankinter y Abanca
    """

    try:
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            contenido = f.read().lower()

            if (
                "detalle pagos realizados" in contenido
                or "detalle del abono que le hemos realizado" in contenido
            ):
                return "NO_VALIDO"

            if "abanca" in contenido or "bankinter" in contenido:
                return "VALIDO"
            else:
                return "NO_VALIDO"
    except Exception as e:
        return f"ERROR: {e}"


def escribir_texto_a_archivo_txt(ruta_archivo, texto):
    """
    Lee un documento (.doc, .docx, etc.) y guarda su contenido en un archivo .txt
    en la misma ubicación y con el mismo nombre base.

    Args:
        ruta_archivo (str): Ruta del documento original.

    Returns:
        str: Ruta del archivo .txt generado.
    """
    # Obtener nombre sin extensión .doc/.docx
    nombre_base = os.path.splitext(os.path.basename(ruta_archivo))[0]
    ruta_dir = os.path.dirname(ruta_archivo)
    ruta_txt = os.path.join(ruta_dir, f"{nombre_base}.txt")

    # Escribir el texto en el nuevo archivo .txt
    escribir_archivo_txt(ruta_txt, texto)

    return ruta_txt


def convertir_doc_a_docx(doc_path):
    try:
        word = win32.gencache.EnsureDispatch("Word.Application")
        doc = word.Documents.Open(doc_path)
        new_path = os.path.splitext(doc_path)[0] + ".docx"
        doc.SaveAs(new_path, FileFormat=16)  # 16 = wdFormatDocumentDefault (.docx)
        doc.Close()
        word.Quit()
        return new_path
    except Exception:
        raise ErrorConversionWord(
            doc_path, mensaje="Error al convertir el archivo .doc a .docx"
        )


def extraer_texto_word(path):
    ext = os.path.splitext(path)[1].lower()

    if ext == ".doc":
        path = convertir_doc_a_docx(path)

    elif ext != ".docx":
        raise FormatoArchivoNoSoportado(ext)

    try:
        doc = Document(path)
        return "\n".join([p.text for p in doc.paragraphs])

    except PackageNotFoundError as e:
        # Si el archivo no se encuentra o está corrupto
        raise ArchivoNoEncontradoError() from e

    except Exception as e:
        # Cualquier otro error al leer el archivo
        raise ErrorLecturaWord() from e


def listar_pdfs(ruta_carpeta):
    """Devuelve una lista con las rutas de todos los archivos PDF en la carpeta."""
    patron = os.path.join(ruta_carpeta, "*.pdf")
    return glob.glob(patron)


def listar_txt(ruta_carpeta):
    """Devuelve una lista con las rutas de todos los archivos PDF en la carpeta."""
    patron = os.path.join(ruta_carpeta, "*.txt")
    return glob.glob(patron)


def parsear_datos_archivo(nombre_archivo):
    """Obtiene empresa, trabajador y NIF a partir del nombre del archivo."""
    base = os.path.basename(nombre_archivo)
    partes = base.split("-")
    empresa = partes[1] if len(partes) > 1 else ""
    trabajador = partes[2] if len(partes) > 2 else ""
    nif = os.path.splitext(partes[3])[0] if len(partes) > 3 else ""
    return empresa, trabajador, nif


def construir_excel_desde_responses(responses_dir, ruta_excel):
    """Genera un Excel a partir de los archivos de respuesta del clasificador.

    Recorre los archivos ``classifier_response.txt`` (nuevo formato) o
    ``*_classifier_response.txt`` (formato legado) dentro de ``responses_dir``
    y registra el campo "Tipo" en la hoja "Clasificador" del Excel.
    """

    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Clasificador"
    hoja.append(["Archivo", "Tipo DOC"])

    for raiz, _, archivos in os.walk(responses_dir):
        for nombre in sorted(archivos):
            ruta_archivo = os.path.join(raiz, nombre)

            if nombre == "classifier_response.txt":
                carpeta_documento = os.path.basename(os.path.dirname(raiz))
                nombre_pdf = f"{carpeta_documento}.pdf"
            elif nombre.endswith("_classifier_response.txt"):
                nombre_pdf = nombre.replace("_classifier_response.txt", ".pdf")
            else:
                continue

            with open(ruta_archivo, "r", encoding="utf-8") as archivo:
                try:
                    datos = json.loads(archivo.read())
                    tipo = datos.get("Tipo", "")
                except json.JSONDecodeError:
                    tipo = ""

            hoja.append([nombre_pdf, tipo])

    libro.save(ruta_excel)
    return ruta_excel


def contiene(texto, string):
    """Devuelve True si `string` está contenido en `texto`, ignorando espacios.

    Es tolerante a None: si alguno es None, devuelve False sin lanzar error.
    """
    if texto is None or string is None:
        return False
    else:
        return str(string).replace(" ", "") in str(texto).replace(" ", "")


# ------------------------------
# Normalización y matching de nombres de empresa
# ------------------------------

JURIDICAS = {
    # abreviaturas frecuentes
    "sa",
    "sau",
    "sl",
    "slu",
    "sal",
    "sll",
    "srl",
    "slp",
    # descripciones
    "sociedad",
    "anonima",
    "anónima",
    "limitada",
    "unipersonal",
    "laboral",
    "profesional",
    # otros marcadores vistos en datos
    "ett",
}
STOPWORDS_ES = {"y", "e", "de", "del", "la", "el", "los", "las"}


def _quitar_acentos(s: str) -> str:
    if not s:
        return ""
    return "".join(
        c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"
    )


def _pre_split_formas_pegadas(s: str) -> str:
    # Inserta espacio si encuentra sa/sau/sl/slu pegado a otra palabra: "sauelecnor" -> "sau elecnor"
    s = re.sub(r"\b(sau|slu|sa|sl)(?=[a-záéíóúñ])", r"\1 ", s)
    return s


def _normaliza_tokens(nombre: str) -> list[str]:
    s = _quitar_acentos((nombre or "").strip()).lower()
    s = s.replace("&", " y ")
    s = _pre_split_formas_pegadas(s)
    # Sustituye puntuación por espacios
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    tokens = [t for t in s.split(" ") if t]
    # Filtra tokens
    filtrados = [
        t
        for t in tokens
        if t not in JURIDICAS
        and t not in STOPWORDS_ES
        and len(t) > 1  # descarta letras sueltas como s.a.u -> s a u
    ]
    return filtrados


def _coverage(a_tokens: set[str], b_tokens: set[str]) -> float:
    if not a_tokens or not b_tokens:
        return 0.0
    inter = len(a_tokens & b_tokens)
    return inter / min(len(a_tokens), len(b_tokens))


def similitud_nombres(a: str, b: str) -> float:
    tokens_a = _normaliza_tokens(a)
    tokens_b = _normaliza_tokens(b)

    ta, tb = set(tokens_a), set(tokens_b)
    cov = _coverage(ta, tb)

    tokens_str_a = " ".join(tokens_a)
    tokens_str_b = " ".join(tokens_b)
    dif_tokens = (
        SequenceMatcher(None, tokens_str_a, tokens_str_b).ratio()
        if (tokens_str_a or tokens_str_b)
        else 0.0
    )

    joined_a = "".join(tokens_a)
    joined_b = "".join(tokens_b)
    dif_joined = (
        SequenceMatcher(None, joined_a, joined_b).ratio()
        if (joined_a or joined_b)
        else 0.0
    )

    return max(cov, dif_tokens, dif_joined)


def coincide_nombre(a: str, b: str, umbral: float = 0.88) -> bool:
    return similitud_nombres(a, b) >= umbral


INVALID_PATH_CHARS = '<>:"/\\|?*'


def _sanear_nombre_carpeta(nombre):
    """Normaliza el nombre eliminando caracteres invalidos para carpetas."""
    if not nombre:
        return "Documento"
    traduccion = str.maketrans({c: " " for c in INVALID_PATH_CHARS})
    nombre_limpio = nombre.translate(traduccion)
    nombre_limpio = re.sub(r"\s+", " ", nombre_limpio).strip()
    nombre_limpio = nombre_limpio.rstrip(".")
    if not nombre_limpio:
        nombre_limpio = "Documento"
    if len(nombre_limpio) > 150:
        nombre_limpio = nombre_limpio[:150].rstrip()
    return nombre_limpio


def construir_nombre_carpeta_documento(
    nombre_archivo_sin_txt, tipo_documento: Optional[str] = None
):
    """Construye un nombre de carpeta compacto para almacenar las respuestas.

    Si el nombre del archivo no contiene la estructura esperada con guiones,
    se genera un nombre basado en el tipo de documento y la marca temporal actual.
    """
    base = (nombre_archivo_sin_txt or "").strip()
    tipo_normalizado = (tipo_documento or "Documento").strip() or "Documento"
    tipo_upper = tipo_normalizado.upper()
    fallback_nombre = f"{tipo_normalizado}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    if not base:
        return _sanear_nombre_carpeta(fallback_nombre)

    # Casos específicos para tipos Ecoordina, donde solo interesa conservar la parte
    # posterior al primer guion y anteponer la tipología normalizada.
    if tipo_upper in {"APTOS_MEDICOS", "CERTIFICADOS_SS"} and " - " in base:
        _, resto = base.split(" - ", 1)
        resto = resto.strip()
        if resto:
            return _sanear_nombre_carpeta(f"{tipo_upper} - {resto}")
        return _sanear_nombre_carpeta(tipo_upper)

    tiene_guion = " - " in base
    partes = base.split(" - ", 1)
    pre = partes[0]
    post = partes[1].strip() if len(partes) == 2 else ""

    tokens = re.split(r"[\s_]+", pre)
    candidatos = []
    for token in tokens:
        token = token.strip()
        if not token:
            continue
        token_limpio = re.sub(r"[^A-Za-z0-9]", "", token)
        if token_limpio:
            candidatos.append((token, token_limpio.upper()))

    preferencias = (
        "RNTTC2",
        "RNT",
        "ALTA",
        "TC1",
        "TC2",
        "RLC",
        "TC",
    )
    prefijo = None
    for original, token_upper in candidatos:
        if any(token_upper.startswith(pref) for pref in preferencias):
            prefijo = token_upper
            break

    if not prefijo and candidatos:
        prefijo = candidatos[0][1]

    if post and prefijo:
        nombre = f"{prefijo} - {post}"
    elif post:
        nombre = post
    elif prefijo:
        nombre = prefijo
    else:
        nombre = base

    if not tiene_guion or not candidatos:
        return _sanear_nombre_carpeta(fallback_nombre)

    return _sanear_nombre_carpeta(nombre)

def preparar_directorio_responses(
    ruta_txt: str, ruta_csv: str, tipo_documento: Optional[str] = None
) -> str:
    """Crea (si es necesario) la carpeta de Responses asociada al documento."""
    nombre_archivo = os.path.basename(ruta_txt)
    nombre_archivo_sin_txt = os.path.splitext(nombre_archivo)[0]
    nombre_carpeta_documento = construir_nombre_carpeta_documento(
        nombre_archivo_sin_txt, tipo_documento
    )
    carpeta_documento = os.path.join(ruta_csv, nombre_carpeta_documento)
    os.makedirs(carpeta_documento, exist_ok=True)
    ruta_responses = os.path.join(carpeta_documento, "Responses")
    os.makedirs(ruta_responses, exist_ok=True)
    return ruta_responses
