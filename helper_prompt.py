from helper_excepciones import *
from typing import List, Union
from pydantic import BaseModel, field_serializer, ValidationError

# -------------------- CLASES Pydantic --------------------


# Modelo de Facturas
class ModeloFactura(BaseModel):
    Num_Factura: str
    Fecha_Factura: str
    Nombre_Proveedor: str
    ID_Proveedor: str
    Direccion_Proveedor: str
    Nombre_Comprador: str
    ID_Comprador: str
    Direccion_Comprador: str
    Base_Imponible: List[float]
    Descuento: List[float]
    Porcentaje_IVA: List[float]
    IVA: List[float]
    Importe_Total: float
    Moneda: str


class documentInfo(BaseModel):
    banco: Union[str, None]
    nombreCliente: Union[str, None]
    nombreProveedor: Union[str, None]
    CIF: Union[str, None]
    numReferencia: Union[str, None]
    fechaDocumento: Union[str, None]
    tipoInteres: Union[float, None]
    comision: Union[float, None]
    motivo_error: Union[str, None]

    @field_serializer("tipoInteres", "comision")
    def serialize_float(self, v, info):
        """Aplica formato de 4 decimales a valores float"""
        return f"{v:.4f}" if isinstance(v, float) else v


class facturas(BaseModel):
    nFactura: Union[str, None]
    importe: Union[float, None]
    moneda: Union[str, None]
    fechaVencimiento: Union[str, None]

    @field_serializer("importe")
    def serialize_float(self, v, info):
        """Aplica formato de 4 decimales a valores float"""
        return f"{v:.4f}" if isinstance(v, float) else v


class CMES(BaseModel):
    documentInfo: documentInfo
    facturas: List[facturas]  # Lista de facturas


class Classifier(BaseModel):
    Tipo: Union[str, None]
    Explicacion: str


class Avales(BaseModel):
    NIFAvalado: Union[str, None]
    Beneficiario: Union[str, None]
    NIFBeneficiario: Union[str, None]
    Importe: Union[float, None]
    NumeroAval: Union[str, None]
    NumeroOperacion: Union[str, None]
    FechaVencimiento: Union[str, None]
    FechaEmision: Union[str, None]
    NExpediente: Union[str, None]

    @field_serializer("Importe")
    def serialize_float(self, v, info):
        """Aplica formato de 4 decimales a valores float"""
        return f"{v:.4f}" if isinstance(v, float) else v


class SolicitudesAvales(BaseModel):
    FechaVencimiento: Union[str, None]
    NIFAvalado: Union[str, None]
    Beneficiario: Union[str, None]
    NIFBeneficiario: Union[str, None]
    Importe: Union[float, None]

    @field_serializer("Importe")
    def serialize_float(self, v, info):
        """Aplica formato de 4 decimales a valores float"""
        return f"{v:.4f}" if isinstance(v, float) else v


class Contabilizacion_Trans(BaseModel):
    nombreCliente: Union[str, None]


class Trabajador(BaseModel):
    IPF: Union[str, None]
    Importe_Base_Contingencias_Comunes: Union[float, None]
    Moneda: Union[str, None]


class RNT(BaseModel):
    Nombre_Empresa: Union[str, None]
    Codigo_Empresario: Union[str, None]
    Periodo_Liquidacion: Union[str, None]
    Numero_Liquidacion: Union[str, None]
    Numero_Trabajadores: Union[str, None]
    Trabajadores: List[Trabajador]


class ALTA(BaseModel):
    Trabajador: Union[str, None]
    Numero_Afiliacion: Union[str, None]
    CIF_Trabajador: Union[str, None]
    Fecha_Alta: Union[str, None]
    Nombre_Empresa: Union[str, None]


class APTOS_MEDICOS(BaseModel):
    Titulo: Union[str, None]
    Idioma: Union[str, None]
    NIFTrabajador: Union[str, None]
    nombreTrabajador: Union[str, None]
    empresaTrabajador: Union[str, None]
    fechaExamen: Union[str, None]
    fechaEmision: Union[str, None]
    nombreColegiado: Union[str, None]
    numeroColegiado: Union[str, None]
    estado: Union[str, None]
    medicoEspecialista: Union[str, None]
    puestoApto: Union[str, None]
    empresaProveedora: Union[str, None]


class CERTIFICADOS_SS(BaseModel):
    Nombre: Union[str, None]
    NIF: Union[str, None]
    Certificacion: Union[bool, None]
    fechaDocumento: Union[str, None]


def obtener_clase(tipo_documento: str) -> BaseModel:
    if tipo_documento == "Avales":
        return Avales
    elif tipo_documento == "SolicitudesAvales":
        return SolicitudesAvales
    elif tipo_documento == "Contabilizacion_Trans":
        return Contabilizacion_Trans
    elif tipo_documento == "RNT":
        return RNT
    elif tipo_documento == "ALTA":
        return ALTA
    elif tipo_documento == "APTOS_MEDICOS":
        return APTOS_MEDICOS
    elif tipo_documento == "CERTIFICADOS_SS":
        return CERTIFICADOS_SS
    elif tipo_documento == "Facturas_Rydoo":
        return ModeloFactura
    else:
        raise ValueError(
            f"No se encontrÃ³ clase para tipo de documento: {tipo_documento}"
        )


def construirPrompt(tipoDocumento, extracted_text):

    opciones = {
        "CMES": openAI_CMES_Classifier(extracted_text),
        "CMES_texto": openAI_CMES_Classifier_texto(extracted_text),
        "CMES_Santander": openAI_CMES_Santander(extracted_text),
        "CMES_Sabadell": openAI_CMES_Sabadell(extracted_text),
        "CMES_BBVA": openAI_CMES_BBVA(extracted_text),
        "CMES_Caixa": openAI_CMES_Caixa(extracted_text),
        "CMES_Ibercaja": openAI_CMES_Ibercaja(extracted_text),
        "CMES_Deutsche": openAI_CMES_Deutsche(extracted_text),
        "CMES_Abanca": openAI_CMES_Abanca(extracted_text),
        "CMES_Bankinter": openAI_CMES_Bankinter(extracted_text),
        "Avales": openAI_Avales(extracted_text),
        "SolicitudesAvales": openAI_Solicitudes_Avales(extracted_text),
        "Contabilizacion_Trans": openAI_Contabilizacion_Transf(extracted_text),
        "APTOS_MEDICOS": prompt_extraccion_APTOS_MEDICOS(extracted_text),
        "CERTIFICADOS_SS": prompt_extraccion_CERTIFICADOS_SS(extracted_text),
        "Facturas_Rydoo": prompt_extraccion_Facturas_Rydoo(extracted_text),
    }

    # Eleccion de una funcion aleatoriamente si no se especifica un input valido
    if tipoDocumento not in opciones:
        raise ModeloNoExisteError(tipoDocumento)
    # Si el tipoDocumento es vÃ¡lido, devolver la funciÃ³n correspondiente
    return opciones[tipoDocumento]


def construirPrompt_ValEcoordina(tipoDocumento, extracted_text):
    opciones = {
        "Classifier_RNT_TC2": openAI_Classifier_RNT_TC2(extracted_text),
        "RNT": prompt_extraccion_RNT_TC2(extracted_text),
        "ALTA": prompt_extraccion_ALTA(extracted_text),
        "APTOS_MEDICOS": prompt_extraccion_APTOS_MEDICOS(extracted_text),
        "CERTIFICADOS_SS": prompt_extraccion_CERTIFICADOS_SS(extracted_text),
    }
    # Eleccion de una funcion aleatoriamente si no se especifica un input valido
    if tipoDocumento not in opciones:
        raise ModeloNoExisteError(tipoDocumento)
    # Si el tipoDocumento es vÃ¡lido, devolver la funciÃ³n correspondiente
    return opciones[tipoDocumento]


def openAI_CMES_Classifier(texto_ext):
    prompt = (
        "A continuaciÃ³n, tienes el texto de un documento de facturas. Tu tarea es identificar el banco emisor del documento y si el documento es vÃ¡lido o no. El documento podrÃ­a estar en catalÃ¡n. "
        "Tu primera tarea es identificar si el documento es vÃ¡lido o no. Los documentos vÃ¡lidos son aquellos de anticipos con pago a vencimiento, anticipos simulados, solicitud de anticipo, cesiÃ³n de crÃ©ditos o gestiÃ³n de un pago por parte de un banco en una fecha de vencimiento, Facturas/crÃ©ditos con posibilidad de solicitar anticipo o comunicado de gestiÃ³n de pago de facturas.  "
        "Quedan excluidos todos aquellos documentos que se refieran a documentos de pago y liquidaciÃ³n, documentos de facturas pagadas a vencimiento, ingresos, justificantes de pagos de facturas, LIQUIDACIÃ“N POR FACTORIZACIÃ“N DE CRÃ‰DITOS, facturas simples, informe de facturas nacionales o liquidaciones de facturas."
        "Si el documento no es vÃ¡lido devuelve 'EXCLUIDO'"
        "Los documentos en los que no aparezca especificado el banco de manera explÃ­cita son EXCLUIDOS. No identifiques el banco mediante el cÃ³digo de cuenta o IBAN, si no lo pone EXPLICITO, el documento serÃ¡ EXCLUIDO."
        "Los documentos de simulaciÃ³n de anticipos en los que no aparezcan fechas de vencimientos de las facturas son documentos de liquidaciÃ³n y son EXCLUIDOS. "
        "Los documentos de Bankinter que digan Anticipar Facturas son vÃ¡lidos y del tipo CMES_Bankinter."
        "Los documentos de Bankinter de Ã³rdenes de pago a favor de clientes que vienen redactados en formalo mail son vÃ¡lidos y del tipo CMES_Bankinter. "
        "Los documentos de DeutscheBank que digan Carta Oferta al Proveedor son vÃ¡lidos y del tipo CMES_Deutsche."
        "Los anticipos simulados de la banca digital de Caixabank estÃ¡n incluidos y son CMES_Caixa, en ellos aparecen dos grupos de datos, Datos generales y Datos de anticipo simulado. Si lo identificas, aunque no aparezca el banco explicitamente, devuelve CMES_Caixa."
        "Los documentos del Santander que hablen de condiciones particulares de anticipo o solicitud de anticipo estan incluidos y tendrÃ¡s que devolver CMES_Santander."
        "Si en un documento valido del Santander aparece Banco: y otro de los bancos, ignorarlo, el documento es vÃ¡lido y hay que devolver CMES_Santander. "
        "Los posibles bancos emisores son siete: Santander, BBVA, CaixaBank, IberCaja, DeutscheBank, Bankinter o Sabadell. "
        "Debes analizar el contenido del texto cuidadosamente y determinar cuÃ¡l es el banco que ha emitido el documento. "
        "IMPORTANTE: "
        "- No te dejes confundir si en el documento aparecen nombres de otros bancos en contextos como ciudades (ejemplo: Santander, Sabadell) o como clientes, busca el banco emisor de la factura. "
        "- Solo identifica el banco emisor real del documento. "
        "- Vas a devolver un json con dos valores: "
        "       - Tipo: contendrÃ¡ el resultado del analisis del documento. "
        "       - ExplicaciÃ³n: contendrÃ¡ la explicaciÃ³n de por quÃ© has seleccionado el tipo. "
        "El Tipo tendrÃ¡ ESTRICTAMENTE uno de los siguientes valores: "
        "- CMES_Santander si el emisor es Santander. "
        "- CMES_BBVA si el emisor es BBVA. "
        "- CMES_Sabadell si el emisor es Sabadell. "
        "- CMES_Caixa si el emisor es CaixaBank. "
        "- CMES_Ibercaja si el emisor es Ibercaja. "
        "- CMES_Deutsche si el emisor es Deutsche Bank. "
        "- CMES_Bankinter si el emisor es Bankinter. "
        "- EXCLUIDO si el tipo de documento no es vÃ¡lido "
        "IMPORTANTE. Devuelvelo en un JSON limpio, no escribas que es json o comillas, quiero el formato exacto de un json para que se detecte correctamente posteriormente."
        "EJEMPLO: "
        "{"
        '   "Tipo": "CMES_Santander",'
        '   "ExplicaciÃ³n": "Motivos de selecciÃ³n..."'
        "}."
        "Texto del documento:\n" + texto_ext
    )

    mensaje_txt = [
        {
            "role": "system",
            "content": "Eres el encargado de clasificar documentos financieros. Tu tarea es identificar con precisiÃ³n el banco emisor del documento analizado.",
        },
        {"role": "user", "content": prompt},
    ]

    return mensaje_txt


def openAI_CMES_Classifier_texto(texto_ext):
    prompt = (
        "A continuaciÃ³n, tienes el texto de un email. Tu tarea es identificar si el email recoge un documento de facturas vÃ¡lido y en ese caso el banco emisor del documento. El documento podrÃ­a estar en catalÃ¡n. "
        "Tu primera tarea es identificar si el documento es vÃ¡lido o no. Los documentos vÃ¡lidos son aquellos de anticipos con pago a vencimiento, anticipos simulados, solicitud de anticipo, cesiÃ³n de crÃ©ditos, notificaciÃ³n de pago, Ã³rdenes de pago a favor de clientes.  "
        "Quedan excluidos todos aquellos documentos que se refieran a liquidaciÃ³n, documentos de facturas pagadas a vencimiento, ingresos, justificantes de pagos de facturas, LIQUIDACIÃ“N POR FACTORIZACIÃ“N DE CRÃ‰DITOS, facturas simples, detalles de pagos realizados o liquidaciones de facturas."
        "Los documentos de Bankinter de Ã³rdenes de pago a favor de clientes que vienen redactados en formalo mail son vÃ¡lidos y del tipo CMES_Bankinter. "
        "Si el documento no es vÃ¡lido devuelve 'EXCLUIDO'"
        "Los posibles bancos emisores son: Abanca y Bankinter."
        "Debes analizar el contenido del texto cuidadosamente y determinar cuÃ¡l es el banco que ha emitido el documento. "
        "IMPORTANTE: "
        "- Solo identifica el banco emisor real del documento. "
        "- Vas a devolver un json con dos valores: "
        "       - Tipo: contendrÃ¡ el resultado del analisis del documento. "
        "       - ExplicaciÃ³n: contendrÃ¡ la explicaciÃ³n de por quÃ© has seleccionado el tipo. "
        "El Tipo tendrÃ¡ ESTRICTAMENTE uno de los siguientes valores: "
        "- CMES_Abanca si el emisor es Abanca. "
        "- CMES_Bankinter si el emisor es Bankinter. "
        "- EXCLUIDO si el tipo de documento no es vÃ¡lido "
        "IMPORTANTE. Devuelvelo en un JSON limpio, no escribas que es json o comillas, quiero el formato exacto de un json para que se detecte correctamente posteriormente."
        "EJEMPLO: "
        "{"
        '   "Tipo": "CMES_Abanca",'
        '   "ExplicaciÃ³n": "Motivos de selecciÃ³n..."'
        "}."
        "Texto del documento:\n" + texto_ext
    )

    mensaje_txt = [
        {
            "role": "system",
            "content": "Eres el encargado de clasificar documentos financieros. Tu tarea es identificar con precisiÃ³n el banco emisor del documento analizado.",
        },
        {"role": "user", "content": prompt},
    ]

    return mensaje_txt


def openAI_CMES_Santander(texto_ext):

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuacion es un documento del cual tienes que extraer los siguientes campos. Si no aparece, devolver un null."
        "-banco. No hay que extraerlo, hay que escribir SANTANDER."
        "-nombreCliente. Este campo siempre aparece."
        "-nombreProveedor. Este campo siempre aparece."
        "-CIF. Si el NIF empieza por 'ES', eliminar 'ES'"
        "-numReferencia. Si no aparece poner null."
        "-fechaDocumento. Aparece con el siguiente formato en el documento: 11 de Marzo de 2024. Generalmente se situa antes del parrafo que explica cÃ³mo pedir mÃ¡s informaciÃ³n y al lado de la informaciÃ³n del proveedor. Formatealo a dd/mm/yyyy. "
        "-tipoInteres (%). Dentro de condiciones particulares, seleccionar tipo de interÃ©s de la columna Hasta 30. Si pone IR + 4.50% poner 4.50. No incluir el simbolo %. "
        "-comision (%). Dentro de condiciones particulares, seleccionar la comision recogida en la columna Hasta 30. No incluir el simbolo %. Si no aparece poner null."
        "-DetalleFacturas. Obtener la tabla que contiene estos campos, NO saltarse ninguna factura aunque muchos de os campos esten vacios. Si hay nFactura, incluirla:"
        "   -nFactura. En la columna hay dos valores, un cÃ³digo de factura y un nÃºmero entre parentesis, incluir los dos. Incluir TODO el contenido de la columna nÂº Factura. Suele tener dos campos, el nÃºmero de factura y una referencia entre parÃ©ntesis. Incluir esa referencia. Ej : 7600178699 (2024000214)"
        "   -importe"
        "   -moneda"
        "   -fechaVencimiento"
        "IMPORTANTE. Devuelvelo en un JSON limpio, no escribas que es json o comillas, quiero el formato exacto de un json para que se detecte correctamente posteriormente."
        "EJEMPLO: "
        "{"
        '"documentInfo": {'
        '    "banco": "SANTANDER",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd.",'
        '    "CIF": "B12345678",'
        '    "numReferencia": "16531878",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "},"
        '"facturas": ['
        "    {"
        '        "nFactura": "7600178699 (2024000214)",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    }"
        "    // Se pueden agregar mas facturas segun sea necesario"
        "]"
        "}"
        "\nEl texto es el siguiente:\n" + texto_ext
    )

    mensaje_txt = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return mensaje_txt


def openAI_CMES_Sabadell(texto_ext):

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuacion es un documento del cual tienes que extraer los siguientes campos. Si no aparece, devolver un null."
        "-banco. No hay que extraerlo, hay que escribir SABADELL."
        "-nombreCliente. Aparece como el contratante del banco Sabadell"
        "-nombreProveedor. Aparece en la cabecera del documento. Al lado de la direcciÃ³n."
        "-CIF. Si el NIF empieza por 'ES', eliminar 'ES'"
        "-numReferencia. AÃ±adir solo si aparece numero de referencia explicitamente indicado."
        "-fechaDocumento. Este campo SIEMPRE aparece. Aparece con el siguiente formato en el documento 8 de MarÃ§ de 2024. Formatealo a dd/mm/yyyy. Suele aparecer en el apartado de Modalitat de finanÃ§ament o Modalidad de anticipo. Tambien puede aparecer bajo LiquidaciÃ³n Proveedor. "
        "-TipoInteres (%). Dentro de condiciones bestreta. No incluir el simbolo %."
        "-Comision (%). Dentro de condiciones de la bestreta. No incluir el simbolo %."
        "-DetalleFacturas. Obtener la tabla que contiene estos campos:"
        "   -nFactura. Aparece como Num d'ordre."
        "   -importe. Aparece como Import "
        "   -moneda. Aparece como Divisa"
        "   -fechaVencimiento. Aparece como Venciment"
        "IMPORTANTE. Devuelvelo en un JSON, no escribas que es json o comillas, quiero el formato exacto de un json para que se detecte correctamente posteriormente."
        "EJEMPLO: "
        "{"
        '"documentInfo": {'
        '    "banco": "SABADELL",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd."'
        '    "CIF": "B12345678",'
        '    "numReferencia": "16531878",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "},"
        '"facturas": ['
        "    {"
        '        "nFactura": "FAC001",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    },"
        "    {"
        '        "nFactura": "FAC002",'
        '        "importe": 850.00,'
        '        "moneda": "USD",'
        '        "fechaVencimiento": "10/09/2024",'
        "    }"
        "    // Se pueden agregar mas facturas segun sea necesario"
        "]"
        "}"
        "\nEl texto es el siguiente:\n" + texto_ext
    )

    mensaje_txt = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return mensaje_txt


def openAI_CMES_BBVA(texto_ext):

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuaciÃ³n es un documento del cual tienes que extraer los siguientes campos. "
        "Si no aparece, devolver un null."
        "-banco. No hay que extraerlo, hay que escribir BBVA."
        "-nombreCliente. Identificado como la empresa a la que pertenecen los crÃ©ditos a cargo. "
        "-nombreProveedor.  Identificado como la empresa que cede los crÃ©ditos."
        "-CIF. Incluir solo si aparaece el CIF del cliente, no incluir el CIF del banco ni de la sociedad de sistemas de pago. Suele aparecer Si el CIF empieza por 'ES', eliminar 'ES'. Suele aparecer donde dicen: (en adelante proveedor), con cif... y domicilio. "
        "-numReferencia. Corresponde exclusivamente al NÃºmero de contrato, que siempre tiene el siguiente formato: cuatro grupos de nÃºmeros separados por guiones, seguido de una secuencia numÃ©rica larga. Ejemplo vÃ¡lido: 0182-0999-0517-00000003076318. Elimina los espacios si hay. No seleccionar cÃ³digos con letras o formatos distintos, como FICF_PROV_0001 u otros identificadores similares."
        "-fechaDocumento. Formatealo a dd/mm/yyyy. "
        "-TipoInteres (%).  No incluir el simbolo %. Suele estar en la Tabla C1 en la columna DIF %."
        "-Comision (%). No incluir el simbolo %. "
        "-DetalleFacturas. Extraer todas las tablas que contengan los siguientes campos y unirlas si estÃ¡n fragmentadas en distintas pÃ¡ginas. No ignorar ninguna parte de la tabla y analizar TODO el documento para asegurar que todas las filas sean recuperadas. Si las tablas estÃ¡n divididas, unirlas antes de extraer los datos. La tabla no se considera completa hasta encontrar la fila 'TOTAL REMESA' o 'TOTAL'. Si el documento es muy largo, puede encontrarse en el anexo de cesiÃ³n de crÃ©ditos.: "
        "   -nFactura. Aparece en la columna 'NUM. FACTURA'. Puede incluir letras tambien. Coger SIEMPRE la columna nÃºmero factura, NUNCA nÃºmero de referencia.  "
        "   -importe. Aparece en la columna 'IMPORTE/(EUR)'. "
        "   -moneda. Aparece en la columna FECHA PAGO  en la fila TOTAL REMESA"
        "   -fechaVencimiento. Aparece en la columna Fecha de Pago. Formatealo a dd/mm/yyyy"
        "IMPORTANTE: DevuÃ©lvelo en un JSON limpio, sin escribir que es JSON o incluir comillas extra, "
        "quiero el formato exacto de un JSON para su correcta detecciÃ³n. "
        "EJEMPLO: "
        "{"
        '  "documentInfo": {'
        '    "banco": "BBVA",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd."'
        '    "CIF": "B12345678",'
        '    "numReferencia": "0182-0999-0517-00000001200409",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "  },"
        '  "facturas": ['
        "    {"
        '        "nFactura": "600185798",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    },"
        "    {"
        '        "nFactura": "600185768",'
        '        "importe": 130.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "15/09/2024",'
        "    },"
        "    // Se pueden agregar mÃ¡s facturas segÃºn sea necesario"
        "  ]"
        "}"
        "El texto es el siguiente:\n" + texto_ext
    )

    mensaje_txt = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return mensaje_txt


def openAI_CMES_Caixa(texto_ext):

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuaciÃ³n es un documento del cual tienes que extraer los siguientes campos. Puede estar en espaÃ±ol o catalÃ¡n. "
        "Si no aparece, devolver un null."
        "-banco. No hay que extraerlo, hay que escribir CAIXA."
        "-nombreCliente. Aparece bajo el campo cliente o client. "
        "-nombreProveedor. En la cabecera del documento antes de la direcciÃ³n del proveedor. "
        "-CIF. Incluir solo si aparaece el CIF del cliente, no incluir el CIF del banco ni de la sociedad de sistemas de pago. Si el NIF empieza por 'ES', eliminar 'ES'. "
        "-numReferencia. Indiciado EXPLICITAMENTE como nÃºmero de referencia"
        "-fechaDocumento. Aparece con la forma 27 de noviembre de 2024. Formatealo a dd/mm/yyyy."
        "-TipoInteres (%). Dentro de tipo de interes segun plazo de financiacion o TIPUS INTERÃˆS SEGONS TERMINI FINANCIACIÃ“, en la columna Hasta 30 dias o fins 30 dies. No incluir el simbolo %"
        "-Comision (%). En la columna comision o COMISSIÃ“.  No incluir el simbolo %. "
        "-DetalleFacturas. Obtener las tablas que contienen los siguientes campos, puede haber mÃ¡s de una tabla en el documento, incluir las facturas de todas: "
        "   -nFactura. Aparece en la columna 'NUMERO FACTURA'. "
        "   -importe. Aparece en la columna 'IMPORTE' o importe factura. "
        "   -moneda. AcompaÃ±a al valor del importe. Si solo aparece un simbolo +, poner EUR, si aparece otra moneda, poner la otra. Si no aparece ninguna moneda, poner EUR."
        "   -fechaVencimiento. Aparece en la columna Fecha Vencimiento. Formatealo a dd/mm/yyyy"
        "IMPORTANTE: DevuÃ©lvelo en un JSON limpio, sin escribir que es JSON o incluir comillas extra, quiero el formato exacto de un JSON para su correcta detecciÃ³n. "
        "EJEMPLO: "
        "{"
        '  "documentInfo": {'
        '    "banco": "CAIXA",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd."'
        '    "CIF": "B12345678",'
        '    "numReferencia": "16531878",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "  },"
        '  "facturas": ['
        "    {"
        '        "nFactura": "S/F 7927",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    },"
        "    {"
        '        "nFactura": "S/F 7926",'
        '        "importe": 130.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "15/09/2024",'
        "    },"
        "    // Se pueden agregar mÃ¡s facturas segÃºn sea necesario"
        "  ]"
        "}"
        "El texto es el siguiente:\n" + texto_ext
    )
    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]
    return message_text


def openAI_CMES_Ibercaja(extracted_text):  # ok

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuacion es un documento del cual tienes que extraer los siguientes campos. Si no aparece, devolver un null."
        "-banco. No hay que extraerlo, hay que escribir IBERCAJA."
        "-nombreCliente. Aparece como el contratante del banco Ibercaja, en la casilla Ordenante."
        "-nombreProveedor. Aparece en la cabecera del documento. Encima de la direcciÃ³n postal."
        "-CIF. Aparece en la cabecera del documento, despues de REF: .... y un guiÃ³n -. Si el NIF empieza por 'ES', eliminar 'ES'"
        "-numReferencia. Aparece siempre. EstÃ¡ en la casilla Referencia. En la casilla Referencia pueden aparecer dos o tre bloques de nÃºmeros, coger siempre el primero."
        "-fechaDocumento. Este campo SIEMPRE aparece. Aparece con el siguiente formato en el documento 8 de Marzo de 2.024. Formatealo a dd/mm/yyyy. "
        "-TipoInteres (%). Aparece en Tipo de interes aplicable, donde dice EURIBO A 3 MESES + .... Coger lo que sigue al simbolo +. No incluir el simbolo %."
        "-Comision (%). Aparece donde pone comisiÃ³n. Pero aparece en por mil y no por cien, transformarlo a por cien. Ejemplo: 1.00 por mil serÃ¡ 0.1 %. No incluir el simbolo %."
        "-DetalleFacturas. Obtener la tabla que contiene estos campos:"
        "   -nFactura. Aparece como Referencia Factura. Incluye TODO lo que ponga en la columna. "
        "   -importe. Aparece como Importe. Si aparece un sÃ­mbolo menos - tras el importe, ponerlo delante como importe negativo. "
        "   -moneda. Si no aparece explicitamente poner EUR."
        "   -fechaVencimiento. Aparece como Vencimiento. Formatearlo a dd/mm/yyyy."
        "   Si aparecen en una misma fila dos referencias de factura separadas por una coma, registrar tal cual aparece, no separar en dos filas."
        "   Si aparece separado en una fila FACTURA NETA y luego Esta factura se desglosa en : y varias facturas, registrar unicamente las facturas en que se desglosa, obviar la factura neta. "
        "IMPORTANTE. Devuelvelo en un JSON limpio, no escribas que es json o comillas, quiero el formato exacto de un json para que se detecte correctamente posteriormente."
        "EJEMPLO: "
        "{"
        '"documentInfo": {'
        '    "banco": "IBERCAJA",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd."'
        '    "CIF": "A28220192",'
        '    "numReferencia": "7600164338",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "},"
        '"facturas": ['
        "    {"
        '        "nFactura": "FAC001",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    },"
        "    {"
        '        "nFactura": "FAC002",'
        '        "importe": 850.00,'
        '        "moneda": "USD",'
        '        "fechaVencimiento": "10/09/2024",'
        "    }"
        "    // Se pueden agregar mas facturas segun sea necesario"
        "]"
        "}"
        "\nEl texto es el siguiente:\n" + extracted_text
    )

    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return message_text


def openAI_CMES_Deutsche(extracted_text):  # ok

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuacion es un documento del cual tienes que extraer los siguientes campos. Si no aparece, devolver un null."
        "-banco. No hay que extraerlo, hay que escribir DEUTSCHE."
        "-nombreCliente. Aparece en la casilla CLIENTE ORDENANTE/ POR CUENTA DE."
        "-nombreProveedor. Aparece en la casilla BENEFICIARIO/PROVEEDOR."
        "-CIF. Aparece bajo NIF de la Casilla BENEFICIARIO/PROVEEDOR."
        "-numReferencia. EstÃ¡ en la casilla Referencia de Pago."
        "-fechaDocumento. Este campo SIEMPRE aparece. EstÃ¡ en el canto derecho del documento en la linea Logalty Guid, aparece con tras Date: en formato yyyy/mm/dd. Formatealo a dd/mm/yyyy. "
        "-TipoInteres (%). Aparece en un parrafo como este: 'El tipo de interÃ©s serÃ¡ el que resulte de aplicar al EURIBOR del dÃ­a que Vds. solicitan el anticipo, para el perÃ­odo de referencia, un diferencial de x % puntos porcentuales.' El tipo de interes serÃ¡ el diferencial indicado. No incluir el simbolo %."
        "-Comision (%). Aparece en el parrafo en el que explica que la comisiÃ³n es una u otra en funciÃ³n de si se realiza el pagp a traves de cuenta en Deutsche Bank o no, seleccionar la comisiÃ³n para este caso. No incluir el simbolo %."
        "-DetalleFacturas. Obtener la tabla que contiene estos campos:"
        "   -nFactura. Aparece en la casilla CONCEPTO FACT. "
        "   -importe. Aparece bajo IMP.FACT. y bajo IMPORTE."
        "   -moneda. Aparece tras el importe. Si no aparece explicitamente poner EUR."
        "   -fechaVencimiento. Aparece como FECHA VENCIMIENTO. Formatearlo a dd/mm/yyyy. No Coger la FECHA FACTURA, SIEMPRE la FECHA VENCIMIENTO, aunque sea repetida para varias facturas."
        "IMPORTANTE. Devuelvelo en un JSON limpio."
        "EJEMPLO: "
        "{"
        '"documentInfo": {'
        '    "banco": "DEUTSCHE",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd."'
        '    "CIF": "A28220192",'
        '    "numReferencia": "7600164338",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "},"
        '"facturas": ['
        "    {"
        '        "nFactura": "FAC001",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    },"
        "    {"
        '        "nFactura": "FAC002",'
        '        "importe": 850.00,'
        '        "moneda": "USD",'
        '        "fechaVencimiento": "10/09/2024",'
        "    }"
        "    // Se pueden agregar mas facturas segun sea necesario"
        "]"
        "}"
        "\nEl texto es el siguiente:\n" + extracted_text
    )

    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return message_text


def openAI_CMES_Abanca(extracted_text):  # ok

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuacion es un texto del cual tienes que extraer los siguientes campos. Si no aparece, devolver un null."
        "-banco. No hay que extraerlo, hay que escribir ABANCA."
        "-nombreCliente. Aparece en ORDENANTE."
        "-nombreProveedor. Aparece en BENEFICIARIO."
        "-CIF. Aparece en CIF, en el BENEFICIARIO."
        "-numReferencia. EstÃ¡ en la casilla Referencia Pago."
        "-fechaDocumento. EstÃ¡ en la casilla Fecha EmisiÃ³n. Formatealo a dd/mm/yyyy. "
        "-TipoInteres (%). Aparece en secciÃ³n Condiciones particulares del anticipo, donde pone TIPO DE INTERES MÃNIMO. No incluir el simbolo %."
        "-Comision (%). Aparece en secciÃ³n Condiciones particulares del anticipo, donde pone COMISION, coger solo el porcentaje. No incluir el simbolo %."
        "-DetalleFacturas. Obtener la tabla que contiene estos campos:"
        "   -nFactura. Aparece en Num.Factura. "
        "   -importe. Aparece en la casilla Importe."
        "   -moneda. Aparece en la casilla Moneda. Si no aparece explicitamente poner EUR."
        "   -fechaVencimiento. Aparece en la casilla Fecha Pago. Formatearlo a dd/mm/yyyy. No Coger la Fecha Factuta, SIEMPRE la Fecha Pago, aunque sea repetida para varias facturas."
        "IMPORTANTE. Devuelvelo en un JSON limpio."
        "EJEMPLO: "
        "{"
        '"documentInfo": {'
        '    "banco": "ABANCA",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd."'
        '    "CIF": "A28220192",'
        '    "numReferencia": "7600164338",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "},"
        '"facturas": ['
        "    {"
        '        "nFactura": "FAC001",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    },"
        "    {"
        '        "nFactura": "FAC002",'
        '        "importe": 850.00,'
        '        "moneda": "USD",'
        '        "fechaVencimiento": "10/09/2024",'
        "    }"
        "    // Se pueden agregar mas facturas segun sea necesario"
        "]"
        "}"
        "\nEl texto es el siguiente:\n" + extracted_text
    )

    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return message_text


def openAI_CMES_Bankinter(extracted_text):  # ok

    # Generar el prompt para Azure OpenAI
    prompt = (
        "El texto que se indica a continuacion es un texto del banco Bankinter del cual tienes que extraer los siguientes campos. Si no aparece, devolver un null."
        "El documento de texto puede ser de dos tipos: "
        "El primer tipo es un documento sencillo que dice Anticipar Facturas, tienes que extraer los siguientes campos. "
        "-banco. No hay que extraerlo, hay que escribir BANKINTER."
        "-nombreCliente. Aparece en Cliente."
        "-nombreProveedor. Aparece en Usuario."
        "-CIF. CIF del Usuario/Proveedor, NO coger el que apararece despÃºes del nombre del cliente. Si no aparece poner null."
        "-numReferencia. Si no aparece poner null. No poner el nÃºmero de factura."
        "-fechaDocumento. En Fecha y Hora, coger solo la fecha. Formatealo a dd/mm/yyyy. "
        "-TipoInteres (%). Si no aparece en formato porcentual, poner null. No incluir el simbolo %."
        "-Comision (%). Si no aparece en formato porcentual, poner null. No incluir el simbolo %."
        "-DetalleFacturas. Obtener la tabla que contiene estos campos:"
        "   -nFactura. Aparece en Factura dentro de Datos generales. "
        "   -importe. Aparece en Importe efectivo."
        "   -moneda. Aparece detrÃ¡s del importe. Si no aparece explicitamente poner EUR."
        "   -fechaVencimiento.Aparece en Fecha vto.. Formatearlo a dd/mm/yyyy."
        "El segundo tipo es un documento en formato mail de gestiÃ³n de orden de pago a favor de un cliente, tienes que extraer los siguientes campos. "
        "-banco. No hay que extraerlo, hay que escribir BANKINTER."
        "-nombreCliente. Aparece en Cliente."
        "-nombreProveedor. Si no aparece poner null."
        "-CIF. CIF del proveedor, si no aparece poner null."
        "-numReferencia. Aparece en la parte superior, en Referencia."
        "-fechaDocumento. EstÃ¡ en la decha de envio del correo. Formatealo a dd/mm/yyyy. "
        "-TipoInteres (%). Aparece en Diferencial, coger solo el porcentaje. No incluir el simbolo %."
        "-Comision (%). Aparece en Comision, coger solo el porcentaje. No incluir el simbolo %."
        "-DetalleFacturas. Obtener la tabla que contiene estos campos. Incluir todas las facturas aunque el importe sea negativo.:"
        "   -nFactura. Aparece en NÂºFactura. "
        "   -importe. Aparece en Importe Nominal. Si el importe es negativo, poner signo menos antes. "
        "   -moneda. Aparece en Divisa. Si no aparece explicitamente poner EUR."
        "   -fechaVencimiento.Aparece en Fecha vto.. Formatearlo a dd/mm/yyyy."
        "IMPORTANTE. Devuelvelo en un JSON limpio."
        "EJEMPLO: "
        "{"
        '"documentInfo": {'
        '    "banco": "BANKINTER",'
        '    "nombreCliente": "Empresa ABC S.A.",'
        '    "nombreProveedor": "Proveedor XYZ Ltd."'
        '    "CIF": "A28220192",'
        '    "numReferencia": "7600164338",'
        '    "fechaDocumento": "25/09/2024"'
        '    "tipoInteres (%)": "3.5",'
        '    "comision (%)": "0.45"'
        "},"
        '"facturas": ['
        "    {"
        '        "nFactura": "FAC001",'
        '        "importe": 1200.50,'
        '        "moneda": "EUR",'
        '        "fechaVencimiento": "10/09/2024",'
        "    },"
        "    {"
        '        "nFactura": "FAC002",'
        '        "importe": 850.00,'
        '        "moneda": "USD",'
        '        "fechaVencimiento": "10/09/2024",'
        "    }"
        "    // Se pueden agregar mas facturas segun sea necesario"
        "]"
        "}"
        "\nEl texto es el siguiente:\n" + extracted_text
    )

    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informacion de documentos bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return message_text


def openAI_Avales(extracted_text):

    prompt = (
        """El texto que se indica a continuaciÃ³n es un aval bancario del cual tienes que extraer los siguientes campos:
        - NIF Avalado. Es la empresa avalada por la entidad bancaria. Devolver siempre en formato "Una sola letra + 8 dÃ­gitos", por ejemplo: A1234567. Si no aparece devolver vacÃ­o. En ocasiones puede aparecer con el prefijo "ES", omÃ­telo.
        - Beneficiario. Es el acreedor, que recibirÃ­a el aval en caso de que la sociedad no pueda responder. Si no aparece devolver vacÃ­o.
        - NIF Beneficiario. Siempre en formato "Una sola letra + 8 dÃ­gitos", por ejemplo: Q209031333. Si no aparece devolver vacÃ­o.
        - Importe. Devolver en formato 12.123,43. Con separador de miles con . y la separaciÃ³n de decimales con ,. Si no aparece devolver vacÃ­o.
        - NÃºmero de aval. Es el nÃºmero del aval generado. Es el nÃºmero inscrito en el Registro Especial de Avales. Si no lo encuentras indica vacÃ­o. Devuelve sin espacios vacÃ­os entre los nÃºmeros.
        - NÃºmero de operaciÃ³n. Es el nÃºmero de la operaciÃ³n generada. No confundir con el nÃºmero de contrato. Si no lo encuentras indica null.
        - Fecha de vencimiento. Fecha de vencimiento del aval, puede ser indefinido. Devolver siempre en formato dd/mm/yyyy, si es indefinido devuelve "INDEFINIDO" y si no identificas fecha de vencimiento ni indefinido indica vacÃ­o.
        - Fecha de emisiÃ³n. Fecha de emisiÃ³n del aval. En los avales de BBVA suele estar escrito en formato "En Barcelona, a {dd} de {mmmm} de {yyyy}.". Devolver siempre en formato dd/mm/yyyy y si no identificas la fecha de emisiÃ³n indica vacÃ­o. 
        - NÂºExpediente/Contrato/Proyecto. Es el nÃºmero de identificacion de contrato/expediente/proyecto/pedido del aval. Puede tener distintos formatos en funciÃ³n del tipo de banco pero estÃ¡ claramente indicado. No confundir con el nÃºmero de registro en el Registro Especial de Avales. No confundir con la clave de obra o el cÃ³digo de identificaciÃ³n de obra. Si no aparece poner null.

         DevuÃ©lvelo siempre en formato JSON. IMPORTANTE. Devuelvelo en un JSON limpio, no escribas que es json o comillas, quiero el formato exacto de un json para que se detecte correctamente posteriormente.Por ejemplo 
            {"NIFAvalado":"Z98765432",
            "Beneficiario":"CONSTRUCCIONES SANCHEZ DOMINGUEZ-SANDO",
            "NIFBeneficiario":"A00000000",
            "Importe":"12.123,43",
            "NumeroAval":"0182001124402",
            "NumeroOperacion":"0999-988-168511900696",
            "FechaVencimiento":"12/01/2022",
            "FechaEmision":"12/01/2022",
            "NExpediente": " 4214/2024"}

        Otro ejemplo:
            {"NIFAvalado":"",
            "Beneficiario":"CONSTRUCCIONES SANCHEZ DOMINGUEZ-SANDO",
            "NIFBeneficiario":"A00000000",
            "Importe":"12.123,43",
            "NumeroAval":"",
            "NumeroOperacion":"",
            "FechaVencimiento":"INDEFINIDO",
            "FechaEmision":"",
            "NExpediente": "3.24/20830.0196"}

    El texto es el siguiente: \n """
        + extracted_text
    )

    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informaciÃ³n de avales bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return message_text


def openAI_Solicitudes_Avales(extracted_text):

    prompt = (
        """El texto que se indica a continuaciÃ³n es una solicitud de aval bancario del cual tienes que extraer los siguientes campos. Si no aparece algÃºn campo, devolver null:
        - Fecha de vencimiento. En formato dd/mm/yyyy. Si no aparece devolver null. 
        - NIF Avalado. Es el NIF/CIF de la empresa avalada por la entidad bancaria. Si identificas que el NIF empieza por "ES" omite esas 2 letras. Si no aparece devolver null.
        - Beneficiario. Es el acreedor, que recibirÃ­a el aval en caso de que la sociedad no pueda responder. Si no aparece devolver null.
        - NIF Beneficiario. Es el NIF/CIF del beneficiario. Si identificas que el NIF empieza por "ES" omite esas 2 letras. Si no aparece devolver null.
        - Importe. Es el importe avalado o importe mÃ¡ximo avalado, aparece en formato numÃ©rico y en formato texto. Aparece siempre.
        DevuÃ©lvelo siempre en formato JSON. IMPORTANTE: DevuÃ©lvelo como un JSON limpio, sin explicaciones, sin etiquetas adicionales, sin comillas triples, sin decir que es JSON. El resultado debe ser solo el objeto JSON, para ser procesado automÃ¡ticamente mÃ¡s adelante.

        Ejemplo 1:
        {
            "FechaVencimiento": "12/01/2022",
            "NIFAvalado": "A08196693",
            "Beneficiario": "CONSTRUCCIONES SANCHEZ DOMINGUEZ-SANDO",
            "NIFBeneficiario": "Q209031333",
            "Importe": "12.123,43"
        }

        Ejemplo 2:
        {
            "FechaVencimiento": "12/08/2024",
            "NIFAvalado": "A08196693",
            "Beneficiario": "UTE ZONA FRANCA",
            "NIFBeneficiario": "B12345678",
            "Importe": "300,00"
        }

        El texto es el siguiente:\n"""
        + extracted_text
    )

    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer informaciÃ³n de solicitudes de avales bancarios.",
        },
        {"role": "user", "content": prompt},
    ]

    return message_text


def openAI_Contabilizacion_Transf(extracted_text):

    prompt = (
        """Extrae el nombre del cliente del concepto de una transferencia bancario que se te va a proporcionar, asegurÃ¡ndote de seguir las condiciones especificadas:
        
        - Si no se puede encontrar el nombre de cliente, responde con "null".
        - En un texto al cual se le han eliminado caracteres como la Ã‘, por lo que tienes que tenerlo en consideraciÃ³n a la hora de buscar.
        - Una entidad bancaria no debe ser identificada como cliente.
        - AsegÃºrate de sacar todas las empresas que aparezcan.
        - AsegÃºrate de que la empresa, organismo pÃºblico o persona fÃ­sica existe en internet antes de devolver el valor.
        - Revisa ya que puede aparecer el CÃ³digo BIC/Swift de una empresa y te puede ayudar a encontrar la empresa.
        - Devuelve el resultado en formato JSON.
        
        # Steps
        
        1. Analiza el concepto bancario para identificar el nombre o razÃ³n social del cliente.
        2. Verifica que el nombre identificado no pertenezca a una entidad bancaria.
        3. Verifica que la empresa, organismo pÃºblico o persona fÃ­sica exista.
        4. Reordena el nombre si es necesario, proporcionando los apellidos primero si es una persona.
        5. Si no aparece, responde con "null".
        6. Formatea el resultado en JSON.
        
        # Output Format
        
        Devuelve un JSON con la clave "nombreCliente". Usa el siguiente formato para el resultado:
        {"nombreCliente":"[NOMBRE CLIENTE]"}

        
        # Examples
        
        - *Input:* 
        - Concepto: `'1600-0ASHL0 ES14900000012005 90000001PREFABRICACIONES Y CONTRATAS SA /ROC/2024DEV30392110003G/URI/AEAT APL'`
        - *Output*:
        {"nombreCliente":"PREFABRICACIONES Y CONTRATAS SA"}
        
        - *Input:*
        - Concepto: `'0500-MBCM0 ES1200540987654300000012Banco Central /FER/20250701TRANSACCION/SEC/AML INV'`
        - *Output*:
        {"nombreCliente": "null"}

        El concepto bancario es el siguiente:"""
        + extracted_text
    )

    message_text = [
        {
            "role": "system",
            "content": "Eres el encargado de extraer el nombre del cliente del concepto de transferencias bancarias.",
        },
        {"role": "user", "content": prompt},
    ]

    return message_text


def openAI_Classifier_RNT_TC2(extracted_text):
    prompt = (
        """
        Tienes que analizar el siguiente texto que puede corresponder a dos tipos de documentos oficiales en el Ã¡mbito laboral y de la Seguridad Social en EspaÃ±a:
        1. *RNT/TC2*: RelaciÃ³n Nominal de Trabajadores (RNT) o Tarjeta de CotizaciÃ³n (TC2). Son documentos en espaÃ±ol en los que figuran datos de trabajadores y su cotizaciÃ³n en una empresa. Suelen incluir bloques de informaciÃ³n como:
        - "RelaciÃ³n Nominal de Trabajadores"
        - "Datos identificativos de la liquidaciÃ³n"
        - "Bases de cotizaciÃ³n", "Contingencias comunes", "AT y EP", etc.
        - RazÃ³n social de la empresa y relaciÃ³n de trabajadores asociados a la liquidaciÃ³n.
        2. *Alta de Trabajador*: Documento en espaÃ±ol titulado "RESOLUCIÃ“N SOBRE RECONOCIMIENTO DE ALTA: REGIMEN GENERAL" o "INFORME DE SITUACIÃ“N DE ALTA REGIMEN GENERAL", en el que se reconoce el alta de un trabajador en la Seguridad Social en una empresa determinada. Suelen aparecer datos como:
        - Nombre del trabajador
        - NIF/DNI del trabajador
        - Fecha de alta
        - Nombre o CIF de la empresa
        # Tu tarea:
        Analiza el texto que se te proporciona a continuaciÃ³n y responde con un JSON que contenga dos campos:
        - "Tipo": con valor "RNT" o "ALTA", segÃºn el tipo de documento identificado.
        - "Explicacion": una breve explicaciÃ³n de por quÃ© se ha asignado ese tipo, basada en elementos presentes en el texto.
        Si el documento no corresponde a ninguno de los anteriores devuelve lo siguiente en el JSON:
        - "Tipo": "NO VALIDO"
        - "Explicacion": breve explicaciÃ³n de por quÃ© se considera No valido el documento, basada en elementos presentes en el texto.
        Los documentos titulados "INFORME DE TRABAJADORES EN ALTA EN UN CÃ“DIGO DE CUENTA DE COTIZACIÃ“N" no son vÃ¡lidos.
        Texto a analizar:
    """
        + extracted_text
    )
    message_text = [
        {
            "role": "system",
            "content": "Eres un experto clasificador de documentos laborales y Seguridad Social en EspaÃ±a.",
        },
        {"role": "user", "content": prompt},
    ]
    return message_text


def prompt_extraccion_RNT_TC2(extracted_text):
    prompt = """
        **Instrucciones para la extracciÃ³n de datos de RelaciÃ³n Nominal de Trabajadores (RNT)**
        Se requiere extraer informaciÃ³n clave del texto obtenido mediante OCR. La salida debe estructurarse en formato JSON siguiendo las especificaciones detalladas para cada parÃ¡metro.
        # ParÃ¡metros a extraer
        ## Nombre_Empresa (RazÃ³n Social): Cadena que indica el nombre de la empresa o asociaciÃ³n.
        ### UbicaciÃ³n
        - Se encuentra en la secciÃ³n "Datos identificativos de la liquidaciÃ³n", despuÃ©s de "RazÃ³n social".
        ### Reglas
        - Extraer exactamente el nombre que aparece despuÃ©s de "RazÃ³n social".
        - Incluir todo el texto hasta el final de la lÃ­nea.
        ### Ejemplo
        - Si el texto contiene: RazÃ³n social: FEDERACION ALMERIENSE ASOC PERSONAS DISCAPACIDAD
        Devuelve: FEDERACION ALMERIENSE ASOC PERSONAS DISCAPACIDAD
        ## Codigo_Empresario: Cadena que indica el cÃ³digo del empresario.
        ### UbicaciÃ³n
        - Se encuentra en la secciÃ³n "Datos identificativos de la liquidaciÃ³n", despuÃ©s de "CÃ³digo de empresario".
        ### Reglas
        - Extraer el cÃ³digo completo, incluyendo espacios si los hay.
        ### Ejemplo
        - Si el texto contiene: CÃ³digo de empresario: 9 0G04054425
        Devuelve: 9 0G04054425
        ## Periodo_Liquidacion: Cadena que indica el perÃ­odo de liquidaciÃ³n.
        ### UbicaciÃ³n
        - Se encuentra en la secciÃ³n "Datos identificativos de la liquidaciÃ³n", despuÃ©s de "Periodo de liquidaciÃ³n".
        ### Reglas
        - Extraer el rango de fechas exactamente como aparece.
        - Normalmente tiene formato mm/aaaa - mm/aaaa.
        ### Ejemplo
        - Si el texto contiene: Periodo de liquidaciÃ³n: 01/2024-01/2024
        Devuelve: 01/2024-01/2024
        ## Numero_Liquidacion: Cadena que indica el nÃºmero de liquidaciÃ³n.
        ### UbicaciÃ³n
        - Se encuentra en la secciÃ³n "Datos identificativos de la liquidaciÃ³n", despuÃ©s de "NÃºmero de la liquidaciÃ³n".
        ### Reglas
        - Extraer el nÃºmero completo sin modificaciones.
        ### Ejemplo
        - Si el texto contiene: NÃºmero de la liquidaciÃ³n: 04202400207392585
        Devuelve: 04202400207392585
        ## Numero_Trabajadores: Cadena que indica el nÃºmero de trabajadores.
        ### UbicaciÃ³n
        - Se encuentra en la secciÃ³n "Datos identificativos de la liquidaciÃ³n", despuÃ©s de "NÃºmero de trabajadores".
        ### Reglas
        - Extraer solo el nÃºmero, sin texto adicional.
        ### Ejemplo
        - Si el texto contiene: NÃºmero de trabajadores: 128
        Devuelve: 128
        ## Trabajadores: Lista de diccionarios con informaciÃ³n de cada trabajador.
        ### UbicaciÃ³n
        - Se encuentra en la tabla de trabajadores, en las filas que contienen "I.P.F." y "Bases y compensaciones".
        ### Reglas
        - Siempre aparece al menos un trabajador.
        - Cada trabajador estÃ¡ representado por un conjunto de filas en la tabla.
        - Para cada trabajador, extraer:
            - IPF: El valor en la columna "I.P.F."
            - Importe_Base_Contingencias_Comunes: El valor en la columna "Importe" cuando la descripciÃ³n es "BASE DE CONTINGENCIAS COMUNES"
            - Moneda:
                - DevuÃ©lvela en formato ISO 4217 (ej: `EUR`, `USD`)
                - Puede aparecer como sÃ­mbolo, nombre o cÃ³digo
        ### Ejemplo
        - Si el texto contiene:
            I.P.F.: 1075270851Q
            Bases y compensaciones: BASE DE CONTINGENCIAS COMUNES
            Importe: 1.482,76
        Devuelve: {"IPF": "1075270851Q", "Importe_Base_Contingencias_Comunes": "1.482,76"}
        # Instrucciones
        1. Extrae cada parÃ¡metro basandote en los detalles proporcionados.
        2. Comprueba que cumplan las reglas de cada parÃ¡metro.
        3. Devuelve el JSON con todos los parÃ¡metros extraÃ­dos.
        """
    # Prompt empleado para extraer la informaciÃ³n de los RNTs
    message_text = [
        {"role": "system", "content": prompt},
        {
            "role": "user",
            "content": f"Extrae la informaciÃ³n de este RNT como se ha indicado:\n<RNT>\n{extracted_text}\n</RNT>\n",
        },
    ]
    return message_text


def prompt_extraccion_ALTA(extracted_text):
    prompt = """
        **Instrucciones para la extracciÃ³n de datos de ResoluciÃ³n de Alta en RÃ©gimen General**
        Se requiere extraer informaciÃ³n clave del texto obtenido mediante OCR.  
        La salida debe estructurarse en formato JSON siguiendo las especificaciones detalladas para cada parÃ¡metro.
        # ParÃ¡metros a extraer
        ## Trabajador: Nombre completo del trabajador.
        ### UbicaciÃ³n
        - DespuÃ©s de la frase "D./DÃ±a." en el cuerpo del documento.
        ### Reglas
        - Extraer exactamente el nombre completo en mayÃºsculas o como figure.
        ### Ejemplo
        - Texto: "D./DÃ±a. JONAS QUELVEM SANTANA SILVA"
        - Devuelve: "JONAS QUELVEM SANTANA SILVA"
        ## Numero_Afiliacion: NÃºmero de afiliaciÃ³n a la Seguridad Social.
        ### UbicaciÃ³n
        - DespuÃ©s de "nÃºmero de afiliaciÃ³n".
        ### Reglas
        - Extraer solo los dÃ­gitos, manteniendo espacios si los hubiera.
        ### Ejemplo
        - Texto: "con nÃºmero de afiliaciÃ³n 28 1326231628"
        - Devuelve: "28 1326231628"
        ## CIF_Trabajador: NÃºmero de documento nacional de identidad del trabajador.
        ### UbicaciÃ³n
        - DespuÃ©s de "DNI" o "NIE".
        ### Reglas
        - Extraer nÃºmero y letra tal como aparecen.
        ### Ejemplo
        - Texto: "DNI 072225372J"
        - Devuelve: "072225372J"
        ## Fecha_Alta: Fecha en la que se reconoce el alta.
        ### UbicaciÃ³n
        - Puede aparecer despuÃ©s de "con fecha" o en la frase "La fecha de efectos con que se reconoce el alta".
        ### Reglas
        - Extraer la fecha en formato dd/mm/aaaa.
        ### Ejemplo
        - Texto: "con fecha 12/06/2025"
        - Devuelve: "12/06/2025"
        ## Nombre_Empresa: Nombre de la empresa empleadora.
        ### UbicaciÃ³n
        - DespuÃ©s de la frase "como trabajador de".
        ### Reglas
        - Extraer el nombre completo de la empresa, tal como aparece en mayÃºsculas.
        ### Ejemplo
        - Texto: "como trabajador de ACEROS NORTCENTER 76 SOCIEDAD LI"
        - Devuelve: "ACEROS NORTCENTER 76 SOCIEDAD LI"
        # Instrucciones
        1. Extrae cada parÃ¡metro basÃ¡ndote en los detalles proporcionados.
        2. Comprueba que cumpla las reglas de cada parÃ¡metro.
        3. Devuelve un JSON con todos los parÃ¡metros extraÃ­dos.
    """
    message_text = [
        {"role": "system", "content": prompt},
        {
            "role": "user",
            "content": f"Extrae la informaciÃ³n de esta ResoluciÃ³n de Alta como se ha indicado:\n<DOCUMENTO>\n{extracted_text}\n</DOCUMENTO>\n",
        },
    ]
    return message_text


def prompt_extraccion_APTOS_MEDICOS(extracted_text):
    prompt = """
        Eres un experto extractor de informacion de reconocimientos medicos. Tu objetivo es devolver un JSON con los campos solicitados, siguiendo exactamente las reglas descritas mas abajo. Si algun dato no aparece de forma inequivoca, devuelve null en ese campo.
        # Campos a extraer
        ## Titulo
        - Selecciona el encabezado principal del documento. Si no hay uno claro, usa el termino mas representativo como "Reconocimiento medico".
        ## Idioma
        - Indica el idioma identificado en el documento (ejemplos: Espanol, Ingles, Catalan). Devuelvelo capitalizado.
        ## NIFTrabajador
        - Extrae el identificador personal del trabajador (DNI o NIE). Respeta letras y formato tal como aparecen.
        ## nombreTrabajador
        - Devuelve el nombre completo del trabajador en mayusculas. Si aparece en minusculas, conviertelo a mayusculas.
        ## empresaTrabajador
        - Extrae el nombre de la empresa para la que trabaja la persona.
        ## fechaExamen
        - Fecha en la que se realizo el reconocimiento medico. Debe estar en formato dd/MM/aaaa.
        ## fechaEmision
        - Fecha de emision del certificado. Debe estar en formato dd/MM/aaaa.
        ## nombreColegiado
        - Nombre completo del medico firmante o colegiado responsable.
        ## numeroColegiado
        - Numero de colegiado del medico. Devuelvelo sin modificar.
        ## estado
        - Estado final del reconocimiento. Solo puede ser "APTO", "NO APTO" o "APTO CON LIMITACIONES". Usa mayusculas completas.
        ## medicoEspecialista
        - Indica si la persona firmante es especialista en medicina del trabajo. Devuelve "SI" o "NO".
        ## puestoApto
        - Indica el puesto o funciones para las que se considera apto el trabajador. Si se listan varias, devuelvelas en una cadena separada por comas.
        ## empresaProveedora
        - Nombre de la empresa que emite el certificado del reconocimiento medico.
        # Reglas generales
        - Respeta el formato JSON mostrado en el ejemplo.
        - No inventes informacion. Si falta un dato, usa null.
        - Manten los nombres de las claves exactamente como se indican.
    """
    message_text = [
        {"role": "system", "content": prompt},
        {
            "role": "user",
            "content": f"Extrae la informacion de este reconocimiento medico siguiendo las instrucciones:\n<APTOS_MEDICOS>\n{extracted_text}\n</APTOS_MEDICOS>\n",
        },
    ]
    return message_text


def prompt_extraccion_CERTIFICADOS_SS(extracted_text):
    prompt = """
        Eres el encargado de extraer informacion de certificados de la Seguridad Social. Devuelve un unico objeto JSON siguiendo las reglas que se indican a continuacion. Si algun dato no se encuentra de manera concluyente, utiliza null.
        # Campos a extraer
        ## Nombre
        - Extrae el nombre de la empresa o persona fisica exactamente como aparezca.
        ## NIF
        - Extrae el NIF asociado.
        - Si el valor empieza por ES, elimina ese prefijo antes de devolverlo.
        ## Certificacion
        - Devuelve true si el texto certifica que la situacion esta en orden o se encuentra al corriente; en caso contrario, devuelve false.
        - Usa booleanos nativos de JSON: true o false sin comillas.
        ## fechaDocumento
        - Localiza la fecha formal del documento, por ejemplo "8 de Març de 2024".
        - Convierte la fecha al formato dd/MM/yyyy.
        - Asegurate de rellenar ceros iniciales en dia y mes.
        # Reglas generales
        - No inventes informacion.
        - Ajustate a los nombres de clave indicados.
        - Devuelve solo el JSON solicitado, sin comentarios ni texto adicional.
    """
    message_text = [
        {"role": "system", "content": prompt},
        {
            "role": "user",
            "content": f"Extrae la informacion de este certificado de la seguridad social:\n<CERTIFICADO_SS>\n{extracted_text}\n</CERTIFICADO_SS>\n",
        },
    ]
    return message_text


from typing import Union
from pydantic import BaseModel


def prompt_clasificar_factura_validez(textos):
    """
    Crea un prompt para analizar un texto OCR y clasificarlo como 'VALIDO' o 'NO_VALIDO'
    según si corresponde a una factura del tipo esperado.

    Args:
        textos (str): El texto OCR del documento a analizar.

    Returns:
        tuple: El prompt generado.
    """

    prompt = """
        **Instrucciones para la clasificación de documentos OCR**

        Tu tarea es analizar el texto OCR de un documento y determinar si corresponde a una **factura válida** según la tipología estándar de facturas descrita a continuación.

        ---

        ###CRITERIOS PARA UNA FACTURA VÁLIDA

        Un documento se considera **VALIDO** si cumple al menos la mayoría de estas condiciones:

        1. Contiene referencias explícitas a términos como **“Factura”, “Factura Nº”, “Número de factura”, “F. Factura”** o equivalentes.
        2. Incluye al menos una **fecha válida** (formato dd/mm/aaaa o variantes similares).
        3. Muestra información identificativa de **proveedor y comprador**, como nombres de empresa o personas.
        4. Contiene un **identificador fiscal** (CIF, NIF, NIE o VAT) del proveedor y/o comprador.
        5. Incluye **importes económicos** en formato numérico (por ejemplo, “Total”, “Base Imponible”, “IVA”, “Importe total” o símbolos como € / EUR / $).
        6. Presenta una estructura propia de factura: encabezado con emisor, cuerpo con importes, pie con totales.
        7. Puede tener apartados de **método de pago** (“Transferencia”, “Domiciliado”, “IBAN”, “Cuenta bancaria”).

        ---

        ### NO SE CONSIDERA UNA FACTURA VÁLIDA SI:

        - El texto pertenece a **otros documentos administrativos o comerciales**: presupuestos, albaranes, pedidos, recibos, proformas, tickets simples, contratos, nóminas, extractos bancarios, etc.
        - No contiene ninguna referencia a “Factura” ni estructura contable (sin totales, sin IVA, sin importes claros).
        - Solo muestra texto genérico o tablas sin contexto fiscal.
        - Es ilegible o demasiado incompleto para extraer datos contables.

        ---

        ### FORMATO DE RESPUESTA

        Devuelve un JSON con esta estructura (según el modelo Pydantic `Classifier`):

        
        {
        "Tipo": "VALIDO" o "NO_VALIDO",
        "Explicacion": "Breve justificación del resultado basado en el contenido detectado."
        }"""

    # Promt empleado para extraer la información de las Facturas
    message_text = [
        {"role": "system", "content": prompt},
        {
            "role": "user",
            "content": f"Eres el encargado de evaluar si este documento corresponde o no a una factura válida:\n<Factura>\n{textos}\n</Factura>\n",
        },
    ]
    return message_text


# Crear Promt para extraer información de una factura
def prompt_extraccion_Facturas_Rydoo(textos):
    """Crea un prompt para extraer la información de una factura en formato JSON utilizando modelos Pydantic.

    Args:
        textos (str): El texto de la factura del cual se extraerá la información.

    Returns:
        El prompt generado.

    """

    # Promt empleado para extraer la información de las Facturas
    prompt = """**Instrucciones para la extracción de datos de facturas OCR**
        Se requiere extraer información clave del texto obtenido mediante OCR. La salida debe estructurarse en formato JSON siguiendo las especificaciones detalladas para cada parámetro.

        # Contexto del texto del OCR
        En los datos del OCR se diferencia 3 tipos de elementos: "[Texto]", "[Tabla]" y "[Figura]". El tipo de elemento está indicado entre [].
        Todos los elementos tienen tres parámetros:
        - "Pag": Indica la página en la que se encuentra el elemento.
        - "Coordenadas": Indica las coordenas centrales (X, Y) en las que se encuentra el elemento.
        - "Contenido": Indica el contenido elemento.
        
        ## Reglas
        - **La coordenada X indica la posición horizontal (de izquierda a derecha), y la coordenada Y indica la posición vertical (de arriba hacia abajo)**.
        - Las coordenadas (0, 0) se encuentra en la esquina superior izquierda de la página.
        - Las coordenadas (8.27, 0) se encuentra en la esquina superior derecha de la página.
        - Las coordenadas (0, 11.67) se encuentra en la esquina inferior izquierda de la página.
        - Las coordenadas (8.27, 11.67) se encuentra en la esquina inferior derecha de la página.
        - Cuando se hable de ubicacion te tienes que basar únicamente en la página y en las coordenadas centrales.
        - Las respuestas siempre deben de obtenerse del contenido.

        ## Características especiales de los elementos:
        -[Tabla]: El contenido de tabla suele dividirse en cabecera y cuerpo.
        -[Figura]: Dentro de una figura puede haber otros elementos como [Texto Referenciado] o [Tabla Referenciada]

        # Parámetros a extraer

        ## Num_Factura: Se espera texto que combina números, letras y caracteres especiales como "/".

        ### Ubicación
        - Debe encontrarse en campos que mencionen el número de la factura, como "Número", "Nº Factura", "Presupuesto", "F. Proforma", "Documento", "Código" o similares.

        ### Reglas
        - Debe contener al menos un dígito.
        - Siempre debe ir acompañado de los campos que mencionados en Ubicación.
        - No debe contener ni "FACTURA" ni "PROFORMA"
        - Debes extraer exclusivamente el valor del campo que contiene el número de factura, sin combinarlo con valores de otras columnas o campos adyacentes.
        - En documentos con estructuras tabulares (por ejemplo, columnas de Serie, Número, Fecha), asegurarse de extraer únicamente el valor correspondiente al campo 'Número' o su equivalente.
        - No incluir datos adicionales como 'Serie' o 'Fecha' en la extracción.
        - No confundir con el código del cliente.
        - Si no encuentras un campo que mencione el número de factura, devuelve "".

        ### Ejemplos
        - Si el campo "Número" es 2921 , devuelve 2921.
        - Si el campo "Factura Nº" es 14/2002/JA , devuelve 14/2002/JA.
        - Si el campo "Nº Factura" es GRS632 3231 , devuelve GRS632 3231.
        - Si el campo "Presupuesto" es 10030 , devuelve 10030.
        - Si el campo "F. Proforma" es 207 , devuelve 207.

        ## Fecha_Factura: Se espera que sea una fecha asociada a la factura, expresada en formato dd/mm/aaaa.

        ### Ubicación
        - Debe encontrarse en campos que indiquen fechas relacionadas con la factura, como "Fecha", "F.Factura", "Fecha emisión", "Fecha de documento" o similares.

        ### Reglas
        - La fecha debe extraerse en el formato dd/mm/aaaa, incluso si el mes aparece como una palabra completa o un acrónimo.
        - Convertir los meses escritos con palabras o acrónimos a su representación numérica correspondiente (por ejemplo, "Enero" es 01, "Sep" es 09).
        - Si no se encuentra una fecha explícita en el documento o campo adecuado, devolver "".

        ### Ejemplos
        - Si el campo "Fecha" es 03/01/2023 , devuelve 03/01/2023.
        - Si el campo "Fecha emisión" es 15 de Marzo de 2021 , devuelve 15/03/2021.
        - Si el campo "F. Factura" es 10-Ago-2020 , devuelve 10/08/2020.
        - Si el campo "Fecha documento" es 01/Ene/20220030 , devuelve 01/01/2022.

        ## Nombre_Proveedor: Se espera que sea un texto con el nombre de una empresa o un particular que actúe como proveedor en la factura.

        ### Ubicación
        - **Zona inicial**, generalmente antes del nombre del comprador.
        - En la zona inferior, ya que el nombre del proveedor puede aparecer junto al NIF o al registro mercantil.
        - En áreas donde aparezcan términos como "Proveedor", "Empresa", "Emitido por" y "Expedido por". 

        ### Reglas
        - No extraer nombres asociados a etiquetas relacionadas con clientes, como "Cliente", "Facturado a", "Destinatario", "Comprador", "Enviado a".
        - Si el nombre aparece en varios lugares con variaciones (abreviaciones o nombres completos), priorizar el nombre completo que se encuentre al inicio. 
        - Si no se encuentra un nombre explícito del proveedor en las ubicaciones indicadas, devolver "". 

        ### Ejemplos
        - Si en las notas al pie aparece:
        JUAN ARTIGAS COBO.
        B01901234
        Devuelve: "JUAN ARTIGAS COBO".
        - Si en las notas al pie aparece:
        Empresa: Industrias Eléctricas S.A.
        NIF: A-12345678
        Devuelve: "Industrias Eléctricas S.A.".
        - Si aparecen varias versiones como: 
        Cabecera: "VICO SORIA JUAN S.L."
        Pie: "VICO SORIA J."
        Devuelve: "VICO SORIA JUAN S.L.".

        ## ID_Proveedor: Se espera que sea un identificador fiscal válido del proveedor, contemplando formatos como CIF, NIF o NIE.

        ### Ubicación
        - **Zona inicial**, generalmente debajo del nombre del proveedor.
        - Indicado en el contenido de una figura al inicio.
        - Cercano a la razón social o al nombre del proveedor.
        - Junto al registro mercantil.

        ### Reglas
        - Seleccionar únicamente identificadores que cumplan con el formato esperado, combinación de letras y números.
        - Si hay múltiples identificadores en la factura, priorizar el que:
        - Se encuentre cerca de la dirección fiscal del proveedor.
        - Esté relacionado con información sobre registro mercantil con términos como "Reg. Mercantil" o "Inscripción en..."".
        - En caso de que no se encuentre un identificador en las ubicaciones previstas, devolver "".

        ### Ejemplos
        - Si en la cabecera aparece: 
        Talleres López
        NIF: X-12345678
        Devuelve: "X-12345678". 
        - Si en las notas al pie aparece:
        JUAN ARTIGAS COBO.
        B01901234
        Devuelve: "B01901234".
        - Si en la cabecera aparece: 
        Indistrias S.L.
        CIF: X-12345678
        Devuelve: "X-12345678". 

        ## Direccion_Proveedor: Se espera que sea un texto con la dirección fiscal (domicilio social o sede principal) del proveedor que emite la factura.

        ### Ubicación
        - Generalmente aparece cerca del nombre o identificador fiscal (NIF/CIF) del proveedor.
        - Puede estar en la parte superior o inferior de la factura.
        - Puede aparecer acompañada de etiquetas como "Dirección", "Domicilio", "Sede social", "Domicilio fiscal", "Address", "Registered office", o similares.

        ### Reglas
        - Extraer el texto completo que contenga calle, número, código postal, ciudad, provincia y, si aparece, país.
        - Si hay varias direcciones, priorizar la que esté más próxima al NIF o al nombre del proveedor.
        - No incluir información de contacto como teléfono, email o web.
        - Si no se encuentra ninguna dirección clara asociada al proveedor, devolver "".

        ### Ejemplos
        - Si el texto contiene:
        INDUSTRIAS ELÉCTRICAS S.A.
        NIF: A12345678
        Calle Mayor, 25 – 28013 Madrid
        Devuelve: "Calle Mayor, 25 – 28013 Madrid"
        - Si aparece:
        Emitido por: TALLERES LÓPEZ, S.L.
        Domicilio fiscal: Avda. del Trabajo 12, 50008 Zaragoza
        Devuelve: "Avda. del Trabajo 12, 50008 Zaragoza"


        ## Nombre_Comprador: Se espera que sea un texto con el nombre de una empresa o un particular que actúe como comprador en la factura.

        ### Ubicación
        - **Zona inicial**,  generalmente después del nombre del proveedor.
        - En secciones bajo títulos como "Facturado a", "Enviado a", "Comprador", "Destinatario" o "Cliente".
        - Junto con datos de contacto, dirección o el NIF del cliente.
        - Acompañado por un número de factura o referencia específica del cliente.

        ### Reglas
        - Seleccionar el nombre que esté asociado directamente a los campos o términos que indiquen al comprador o cliente.
        - Si hay varias menciones al cliente, priorizar la que esté en las secciones habituales del comprador o acompañada por datos adicionales (dirección, contacto, NIF).
        - Evitar confundir este nombre con datos del proveedor, incluso si aparecen cercanos.
        - En caso de que no se encuentre un nombre explícito del comprador, devolver "".

        ### Ejemplos
        - Si el texto contiene:
        Facturado a: Industrias S.L.
        Calle Luna, 45
        Devuelve: "Industrias S.L.".
        - Si en la tabla aparece:
        Cliente | Dirección
        Gómez Vico Álvaro | Av. Central 123
        Devuelve: "Gómez Vico Álvaro".
        - Si el texto incluye:
        S.A.T. Norte
        Referencia: 10234
        Devuelve: "S.A.T. Norte".

        ## ID_Comprador: Se espera que sea un identificador fiscal válido del cliente, contemplando formatos como CIF, NIF o NIE.

        ### Ubicación
        - **Zona inicial**, generalmente debajo del nombre del comprador.
        - Junto a datos como el número de factura, la forma de pago o el código del cliente.
        - Junto a datos del contacto, dirección o el nombre del cliente.
        - En secciones bajo títulos como "Facturado a", "Enviado a", "Comprador", "Destinatario".


        ### Reglas
        - Seleccionar únicamente identificadores que cumplan con el formato esperado de CIF, NIF o NIE.
        - Si hay múltiples identificadores en la factura, priorizar el que:
        - Esté en en un tabla junto al forma de pago, número de factura o fecha de factura.
        - Esté directamente relacionado con la información del cliente, comprador o destinatario.
        - Aparezca en las secciones específicas para "Facturado a" o sinónimos relacionados.
        - En caso de que no se encuentre un identificador en las ubicaciones previstas, devolver "".

        ### Ejemplos
        - Si el texto contiene:
        Industrias S.L.
        NIF: B01901234
        Devuelve: "B01901234".
        - Si el texto incluye:
        Gómez Vico Álvaro
        X-44345678
        Devuelve: "X-44345678".
        - Si en las notas al pie aparece:
        Comprador: S.A.T. Norte
        Cod.Cliente: 1243
        CIF:23456787J
        Devuelve: "23456787J".
        - Si en el encabezado aparece:
        | PROFORMA Nº: 24M/8 | NIF/CIF: V-21.514.922 |
        | FECHA: 16/09/2024 | Nº HOJA: 1 de 1 |
        Devuelve: "V21514922"

        ## Direccion_Comprador: Se espera que sea un texto con la dirección fiscal del cliente o comprador de la factura.

        ### Ubicación
        - Generalmente aparece junto o debajo del nombre o NIF del comprador.
        - Puede estar bajo encabezados como "Facturado a", "Enviado a", "Cliente", "Destinatario", "Billing Address" o similares.
        - Suele aparecer en la zona media o superior del documento.

        ### Reglas
        - Extraer el texto completo que contenga calle, número, código postal, ciudad, provincia y país (si está disponible).
        - No incluir teléfonos, correos electrónicos ni referencias de contacto.
        - Si hay varias direcciones (por ejemplo, de envío y fiscal), priorizar la que contenga el término "Fiscal" o esté más cerca del NIF.
        - Si no se encuentra dirección fiscal asociada al comprador, devolver "".

        ### Ejemplos
        - Si el texto contiene:
        Facturado a: Industrias S.L.
        NIF: B01901234
        Calle Luna 45, 28027 Madrid
        Devuelve: "Calle Luna 45, 28027 Madrid"
        - Si aparece:
        Cliente: GÓMEZ VICO ÁLVARO
        Dirección fiscal: Av. Central 123, 03001 Alicante
        Devuelve: "Av. Central 123, 03001 Alicante"

        ## Base_Imponible: Se espera que sea una lista de números que indiquen las bases imponibles de la factura. Puede haber múltiples bases imponibles si se aplican diferentes porcentajes de IVA. Ten en cuenta que pueden aparecer valores negativos y es correcto.

        ### Ubicación
        - Generalmente en la sección de totales o resumen financiero de la factura.
        - Suele aparecer en campos como "Base Imponible", "Bruto" o "Subtotal".
        - Puede aparecer en una tabla de desglose de impuestos con múltiples filas si hay diferentes tipos de IVA.

        ### Reglas
        - Extraer todos los valores numéricos correspondientes a las bases imponibles.
        - Si hay múltiples bases imponibles (diferentes tipos de IVA), extraer cada una como un elemento de la lista.
        - Si solo existe una base imponible, devolver una lista con un solo elemento.
        - No confundir con el importe total, ya que este incluye impuestos.
        - Cada base imponible debe ser menor que el "Importe_Total".
        - El número de elementos debe coincidir con el número de elementos en Porcentaje_IVA, IVA y Descuento.
        - En caso de no encontrar bases imponibles explícitas, devolver lista vacía.
        - Pueden aparecer valores negativos.

        ### Ejemplos
        - Si hay una sola base: Base Imponible: 1031,5 → devuelve [1031.5000]
        - Si hay múltiples bases:
        Base IVA 21%: 770,00
        Base IVA 10%: 200,00 → devuelve [770.0000, 200.0000]
        - Si el campo "Subtotal" es '23.424,761', devuelve [23424.7610].

        ## Descuento: Se espera que sea una lista de números que indiquen las cantidades de dinero aplicadas como descuento o bonificación para cada base imponible.

        ### Ubicación
        - Generalmente en la sección de totales o resumen financiero de la factura.
        - Suele aparecer en campos como "Descuento", "Dcto" o "Bonificación".
        - Puede aparecer asociado a cada base imponible si hay diferentes tipos de IVA.

        ### Reglas
        - Extraer todos los valores numéricos correspondientes a descuentos, uno por cada base imponible.
        - Si hay múltiples bases imponibles, debe haber el mismo número de descuentos (pueden ser 0.0000 si no aplica descuento a una base específica).
        - Si solo existe una base imponible, devolver una lista con un solo elemento.
        - El número de elementos debe coincidir exactamente con el número de elementos en Base_Imponible, Porcentaje_IVA e IVA.
        - Si no se encuentra un valor explícito de descuento para una base, incluir 0.0000 en esa posición.
        - Pueden aparecer valores negativos.

        ### Ejemplos 
        - Si hay una base sin descuento → devuelve [0.0000]
        - Si hay múltiples bases:
        Base IVA 21%: 770,00 (Descuento: 50,00)
        Base IVA 10%: 200,00 (Sin descuento) → devuelve [50.0000, 0.0000]
        - Si el campo "DTO." es '32,421' para una sola base, devuelve [32.4210].

        ## IVA: Se espera que sea una lista de números que indiquen las cantidades de dinero correspondientes al impuesto sobre el valor añadido (IVA) aplicado para cada base imponible.

        ### Ubicación
        - Generalmente en la sección de totales o resumen financiero de la factura.
        - Suele aparecer en campos como "IVA", "Impuestos", "Cuota" o "Importe IVA".
        - Puede aparecer en una tabla de desglose con múltiples filas si hay diferentes porcentajes de IVA.

        ### Reglas
        - Extraer todos los valores numéricos correspondientes al IVA, uno por cada base imponible.
        - Si hay múltiples bases imponibles con diferentes porcentajes de IVA, extraer cada cuota de IVA correspondiente.
        - El número de elementos debe coincidir exactamente con el número de elementos en Base_Imponible, Porcentaje_IVA y Descuento.
        - Cada IVA debe ser proporcional a su base imponible correspondiente.
        - No devolver porcentajes, solo importes monetarios.
        - Si no se encuentra un valor explícito de IVA para una base, incluir 0.0000 en esa posición.
        - Pueden aparecer valores negativos.

        ### Ejemplos
        - Si hay una sola base: IVA: 161,70 → devuelve [161.7000]
        - Si hay múltiples bases:
        IVA 21% sobre 770,00: 161,70
        IVA 10% sobre 200,00: 20,00 → devuelve [161.7000, 20.0000]
        - Si el campo "Impuestos" es '32,00' para una base, devuelve [32.0000].

        ## Porcentaje_IVA: Se espera que sea una lista de números que indiquen los porcentajes de IVA aplicados a cada base imponible.

        ### Ubicación
        - En la sección de totales de la factura, donde aparece el desglose de IVA
        - En el pie de la factura junto a "Base Imponible", "Cuota IVA"
        - Puede aparecer en una tabla de desglose con múltiples filas si hay diferentes tipos de IVA.

        ### Reglas
        - Extraer todos los porcentajes de IVA, uno por cada base imponible.
        - Si hay múltiples bases imponibles con diferentes porcentajes, extraer cada porcentaje correspondiente.
        - El número de elementos debe coincidir exactamente con el número de elementos en Base_Imponible, IVA y Descuento.
        - Extraer solo el valor numérico del porcentaje (sin el símbolo %).
        - Si no se encuentra información de IVA para una base, incluir 0.0000 en esa posición.

        ### Ejemplos
        - Si hay una sola base: Porct IVA: 21,00 → devuelve [21.0000]
        - Si hay múltiples bases:
        IVA 21% sobre primera base
        IVA 10% sobre segunda base → devuelve [21.0000, 10.0000]
        - Si el campo "%Impuestos" es '21,00' para una base, devuelve [21.0000].

        ## Importe_Total: Se espera que sea un número que indique la cantidad total de dinero correspondiente al importe final de la factura, incluyendo impuestos y cualquier ajuste aplicable. Ten en cuenta que pueden aparecer valores negativos y es correcto.

        ### Ubicación
        - Generalmente en la sección de totales o resumen financiero de la factura.
        - Suele aparecer en campos como "Total", "Importe Total", "Total factura" o "Cantidad final".

        ### Reglas
        - Extraer únicamente el valor numérico correspondiente al importe total de la factura.
        - El "Importe_Total" debe ser siempre mayor que la suma de las "Base_Imponible".
        - En caso de no encontrar un importe total explícito en la factura, devolver 0.0000.
        - Pueden aparecer valores negativos.

        ### Ejemplos
        - Si el campo "Total" es '13.728,354', devuelve 13728.3540.
        - Si el campo "Cantidad Total" es '12.345,67', devuelve 12345.6700.
        - Si el campo "Importe Total" es '60 000,00', devuelve 60000.0000.

        ## Moneda: Se espera que sea una representación de la divisa utilizada en la transacción, devuelta en formato ISO 4217.

        ### Ubicación
        - Generalmente cerca de los campos de totales o importes de la factura.
        - Aparece junto a valores numéricos de los parámetros "Base_Imponible", "Descuento", "IVA", e "Importe_Total".
        - Puede aparecer junto a información de pago o detalles bancarios.
        - Puede estar indicada en el encabezado o pie de página de la factura.
        - Puede encontrarse en secciones que mencionen términos como "Moneda", "Divisa" o "Currency".
        - Puede aparecer en forma de símbolo (€, $, £) o como abreviatura (EUR, USD, GBP).

        ### Reglas
        - Identificar la divisa a partir de:
        - Símbolos (tales como € o $).
        - Nombres completos o abreviaturas de la moneda (EUR, USD, EURO, DOLAR).
        - Convertir cualquier representación de la moneda al formato ISO 4217.
        - Si no se encuentra una moneda explícita en la factura, devolver "".

        ### Ejemplos
        - Si el campo "Total" es '13.728,354 €', devuelve 'EUR'.
        - Si el campo "IVA" es '12.345,67 euros', devuelve 'EUR'.
        - Si el campo "Base Imponible" es '60 000,00 $', devuelve 'USD'. 

        # Reglas adicionales
        - El parámetro 'Nombre_Comprador' no puede ser igual que el 'Nombre_Proveedor'.
        - El parámetro 'ID_Comprador' no puede ser igual que el 'ID_Proveedor'.
        - **IMPORTANTE**: Los campos Base_Imponible, Descuento, Porcentaje_IVA e IVA deben tener exactamente el mismo número de elementos. Si hay 3 bases imponibles, debe haber 3 descuentos, 3 porcentajes de IVA y 3 importes de IVA (algunos pueden ser 0.0000 si no aplican).
        - Para todos los valores numéricos de los parámetros 'Base_Imponible', 'Descuento', 'IVA', 'Importe_Total, 'Precio_Unitario' y 'Num_Unidades', si detectas un punto (`.`), considéralo como un separador de miles, y si detectas una coma (`,`), interprétala como un separador decimal. Si el número incluye espacios para separar los miles (como "7 345,62"), debes eliminar estos espacios y devolver el número correcto. Devuélvelo redondeado a cuatro decimales.
        - Ejemplos:
        - Si la entrada es 7.832 devuelve 7832.0000.
        - Si la entrada es 7 832 devuelve 7832.0000.
        - Si la entrada es 7832,3 devuelve 7832.3000.
        - Si la entrada es 7.832,312 devuelve 7832.3120.

        # Instrucciones
        1. Extrae cada parámetro basandote en su descripción y posibles ubicaciones.
        2. Comprueba que cumplan las reglas de cada parámetro.
        3. **VERIFICA que Base_Imponible, Descuento, Porcentaje_IVA e IVA tengan el mismo número de elementos.**
        4. Comprueba que cumplan también las reglas adicionales.
        5. Devuelve el JSON con todos los parámetros extraídos.
        """

    # Promt empleado para extraer la información de las Facturas
    message_text = [
        {"role": "system", "content": prompt},
        {
            "role": "user",
            "content": f"Extrae la información de esta factura como se ha indicado:\n<Factura>\n{textos}\n</Factura>\n",
        },
    ]
    return message_text
