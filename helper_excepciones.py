# helper_excepciones.py
import json


def manejar_excepcion(error: Exception):
    """Función que maneja y devuelve información sobre la excepción."""
    if isinstance(error, ArchivoNoEncontradoError):
        resultado = {"tipo": "ArchivoNoEncontradoError ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorEscrituraArchivo):
        resultado = {"tipo": "ErrorEscrituraArchivo ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorLecturaArchivo):
        resultado = {"tipo": "ErrorLecturaArchivo ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, TipoDocumentoInvalidoError):
        resultado = {"tipo": "TipoDocumentoInvalidoError ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorProcesamientoOCR):
        resultado = {"tipo": "ErrorProcesamientoOCR ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, PDFProtegidoError):
        resultado = {"tipo": "PDFProtegidoError ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorLlamadaOCRAPI):
        resultado = {"tipo": "ErrorLlamadaOCRAPI ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ModeloNoExisteError):
        resultado = {"tipo": "ModeloNoExisteError ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorDecodificacionJSON):
        resultado = {"tipo": "ErrorDecodificacionJSON ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorValidacion):
        resultado = {"tipo": "ErrorValidacion ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorAbrirPDF):
        resultado = {"tipo": "ErrorAbrirPDF ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, TipoCMESInvalidoError):
        resultado = {"tipo": "TipoCMESInvalidoError ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, ErrorConversionWord):
        resultado = {"tipo": "ErrorConversionWord ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    elif isinstance(error, FormatoArchivoNoSoportado):
        resultado = {"tipo": "FormatoArchivoNoSoportado ", "mensaje": str(error)}
        return json.dumps(resultado, ensure_ascii=False)

    else:
        # Si es una excepción no prevista, se devuelve un error genérico
        resultado = {
            "tipo": "ErrorInesperado",
            "mensaje": f"Error inesperado: {str(error)}",
        }
        return json.dumps(resultado, ensure_ascii=False)


class ErrorBasePersonalizado(Exception):
    """Excepción base para todas las excepciones personalizadas."""

    def __init__(self, mensaje="Ha ocurrido un error"):
        self.mensaje = mensaje
        super().__init__(self.mensaje)


class ArchivoNoEncontradoError(ErrorBasePersonalizado):
    """Excepción cuando no se encuentra un archivo específico."""

    def __init__(self, mensaje="Error, no se encuentra el archivo"):
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}")


class ErrorEscrituraArchivo(ErrorBasePersonalizado):
    """Excepción cuando no se puede escribir en un archivo."""

    def __init__(self, mensaje="Error al escribir en el archivo"):
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}")


class ErrorLecturaArchivo(ErrorBasePersonalizado):
    """Excepción cuando no se puede leer un archivo."""

    def __init__(self, nombrearchivo, mensaje="Error al leer el archivo"):
        self.filename = nombrearchivo
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}: {self.filename}")


class TipoDocumentoInvalidoError(ErrorBasePersonalizado):
    """Excepción cuando el tipo de documento es no válido."""

    def __init__(self, tipo, mensaje="Tipo de documento no válido, debe ser un .txt"):
        self.document_type = tipo
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}: {self.document_type}")


class ErrorProcesamientoOCR(Exception):
    """Excepción base para errores relacionados con el procesamiento OCR."""

    def __init__(self, mensaje=f"Error al procesar el archivo PDF con OCR"):
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}")


class ErrorLlamadaOCRAPI(Exception):
    """Excepción para errores al llamar a la API de Azure OCR."""

    def __init__(
        self,
        api_endpoint,
        mensaje=f"Error al realizar la llamada a la API de OCR en el endpoint",
    ):
        self.mensaje = mensaje
        self.api_endpoint = api_endpoint
        super().__init__(f"{self.mensaje}: {self.api_endpoint}")


class PDFProtegidoError(Exception):
    """Se lanza cuando el archivo PDF está protegido."""

    def __init__(self, mensaje="El archivo PDF está protegido"):
        self.mensaje = mensaje
        super().__init__(f"{mensaje}")


class ModeloNoExisteError(Exception):
    """Excepcion personalizada para indicar que no existe un modelo."""

    def __init__(
        self, tipo_documento, mensaje="No existe un modelo del tipo de documento"
    ):
        self.tipo_documento = tipo_documento
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}: '{self.tipo_documento}'")


class ErrorDecodificacionJSON(ErrorBasePersonalizado):
    """Excepción cuando ocurre un error al intentar decodificar JSON."""

    def __init__(self, mensaje="Error al leer el JSON"):
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}")


class ErrorValidacion(ErrorBasePersonalizado):
    """Excepción cuando ocurre un error de validación en el modelo de Pydantic."""

    def __init__(self, mensaje="Error al validar los datos del fichero"):
        self.mensaje = mensaje
        super().__init__(f"{self.mensaje}")


class ErrorAbrirPDF(Exception):
    """Excepción lanzada cuando ocurre un error al abrir un archivo PDF."""

    def __init__(self, mensaje="No se puede abrir el archivo PDF"):
        super().__init__(f"{mensaje}")
        self.mensaje = mensaje


class TipoCMESInvalidoError(Exception):
    """Se lanza cuando el tipo CMES no es válido."""

    def __init__(self, tipo, explicacion, mensaje="Tipo CMES no válido"):
        super().__init__(f"{mensaje}: {tipo}. {explicacion}")
        self.tipo = tipo
        self.mensaje = mensaje
        self.explicacion = explicacion


class ErrorConversionWord(ErrorBasePersonalizado):
    """Excepción cuando ocurre un error al convertir un archivo .doc a .docx."""

    def __init__(self, mensaje="Error al convertir el archivo .doc a .docx"):
        self.mensaje = mensaje
        super().__init__(self.mensaje)


class ErrorLecturaWord(ErrorBasePersonalizado):
    """Excepción cuando ocurre un error al leer un archivo Word (.docx)."""

    def __init__(self, mensaje="Error al leer el contenido del archivo Word"):
        self.mensaje = mensaje
        super().__init__(self.mensaje)


class FormatoArchivoNoSoportado(ErrorBasePersonalizado):
    """Excepción cuando el archivo no es .doc o .docx."""

    def __init__(self, extension, mensaje="Formato de archivo no soportado"):
        self.extension = extension
        self.mensaje = mensaje
        super().__init__(self.mensaje)
