import os
import shutil
import time
import logging
import json
import re
import unicodedata
from datetime import datetime
from openai import AzureOpenAI, OpenAIError
from helper_excepciones import *
from helper_main import *
from helper_prompt import *
from helper_logs import *
from helper_validacion import *


# Función que inicializa el cliente y lo retorna
def inicializar_Cliente_IA(config):

    deployment = config.AZURE_OPENAI_DEPLOYMENT
    endpoint = config.AZURE_OPENAI_ENDPOINT
    version = config.AZURE_API_VERSION
    clave_suscripcion = config.AZURE_OPENAI_API_KEY
    max_reintentos = config.GPT_MAX_REINTENTOS
    tiempo_espera = config.GPT_TIMEOUT_TIME_LIMIT_SECONDS

    # Inicializar el cliente AzureOpenAI con la configuración cargada
    cliente = AzureOpenAI(
        azure_endpoint=endpoint, api_key=clave_suscripcion, api_version=version
    )
    # Retornar el cliente para ser utilizado en otras funciones
    return cliente, deployment, max_reintentos, tiempo_espera


def _es_valor_afirmativo(valor):
    """Normaliza valores tipo SI/true para tratarlos como booleanos afirmativos."""
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, (int, float)):
        return valor == 1
    if isinstance(valor, str):
        texto = (
            unicodedata.normalize("NFKD", valor)
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        texto = texto.strip().upper()
        return texto in {"SI", "S", "TRUE", "T", "VERDADERO", "YES", "Y", "1"}
    return False


def clasificador_CMES(ruta_txt, csv_ai_archivo, config):

    cliente, deployment, max_reintentos, tiempo_espera = inicializar_Cliente_IA(config)

    dir_entrada = os.path.dirname(ruta_txt)
    archivo = os.path.basename(ruta_txt)  # Obtener el nombre del archivo
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]
    dir_salida = os.path.join(dir_entrada, "Responses")
    os.makedirs(dir_salida, exist_ok=True)  # Crear la carpeta si no existe
    ruta_salida_classifier_txt = os.path.join(
        dir_salida, f"{nombre_archivo_sin_txt}_classifier_response.txt"
    )

    if not archivo.endswith(".txt"):
        raise TipoDocumentoInvalidoError(archivo)

    texto = leer_archivo_txt(ruta_txt)
    mensaje_classifier = construirPrompt("CMES", texto)
    print(f"Detectando banco emisor para {archivo}...")

    for intento in range(max_reintentos):
        try:
            tiempo_inicio = time.time()
            completion = cliente.beta.chat.completions.parse(
                model=deployment,
                messages=mensaje_classifier,
                temperature=0,
                top_p=0.95,
                frequency_penalty=0,
                presence_penalty=0,
                stop=None,
                response_format=Classifier,
            )
            tiempo_fin = time.time()
            tiempo_transcurrido = round(
                tiempo_fin - tiempo_inicio, 2
            )  # Obtener tiempo transcurrido
            break
        except OpenAIError as e:
            print(f"Error en la clasificación de CMES: {e}")
            if intento < max_reintentos - 1:
                logging.warning(
                    f"Esperando {tiempo_espera} segundos antes de reintentar..."
                )
                time.sleep(tiempo_espera)
            else:
                logging.error(
                    "Se ha alcanzado el máximo de intentos. Revisar límites de tarifa."
                )
    logging.info(
        f"Consulta GPT - ejecución completada con éxito.Tiempo transcurrido: {tiempo_transcurrido} segundos"
    )  # Calcular el tiempo transcurrido
    respuesta_classifier = completion.choices[0].message.content
    escribir_archivo_txt(ruta_salida_classifier_txt, respuesta_classifier)

    try:
        # Intentar cargar la respuesta como JSON
        respuesta_json_classifier = json.loads(respuesta_classifier)

        # Intentar validar con Pydantic
        respuesta_obj_classifier = Classifier(**respuesta_json_classifier)

        print(f"Validación extracción classifier exitosa.")

        tipoDocumento = respuesta_obj_classifier.Tipo
        print(f"Tipo documento detectado: {tipoDocumento}")

    except json.JSONDecodeError as e:
        raise ErrorDecodificacionJSON(ruta_salida_classifier_txt, str(e))

    except ValidationError as e:
        raise ValidationError(ruta_salida_classifier_txt, str(e))

    tokens_respuesta = completion.usage.completion_tokens
    tokens_prompt = completion.usage.prompt_tokens

    registrar_llamada_gpt(
        prompt=mensaje_classifier,
        completion=respuesta_classifier,
        tokens_entrada=tokens_prompt,
        tokens_salida=tokens_respuesta,
        nombrearchivo=archivo,
        nombre_modelo=deployment,
        tiempo_transcurrido=tiempo_transcurrido,
        tipoDocumento="CLASSIFIER",
        nombreProceso="CMES_Dispatcher",
        csv_ai_archivo=csv_ai_archivo,
    )

    return tipoDocumento, ruta_salida_classifier_txt


def clasificador_CMES_texto(ruta_txt, csv_ai_archivo, config):

    cliente, deployment, max_reintentos, tiempo_espera = inicializar_Cliente_IA(config)

    dir_entrada = os.path.dirname(ruta_txt)
    archivo = os.path.basename(ruta_txt)  # Obtener el nombre del archivo
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]
    dir_salida = os.path.join(dir_entrada, "Responses")
    os.makedirs(dir_salida, exist_ok=True)  # Crear la carpeta si no existe
    ruta_salida_classifier_txt = os.path.join(
        dir_salida, f"{nombre_archivo_sin_txt}_classifier_response.txt"
    )

    if not archivo.endswith(".txt"):
        raise TipoDocumentoInvalidoError(archivo)

    texto = leer_archivo_txt(ruta_txt)
    mensaje_classifier = construirPrompt("CMES_texto", texto)
    print(f"Detectando banco emisor para {archivo}...")

    for intento in range(max_reintentos):
        try:
            tiempo_inicio = time.time()
            completion = cliente.beta.chat.completions.parse(
                model=deployment,
                messages=mensaje_classifier,
                temperature=0,
                top_p=0.95,
                frequency_penalty=0,
                presence_penalty=0,
                stop=None,
                response_format=Classifier,
            )
            tiempo_fin = time.time()
            tiempo_transcurrido = round(
                tiempo_fin - tiempo_inicio, 2
            )  # Obtener tiempo transcurrido
            break
        except OpenAIError as e:
            print(f"Error en la clasificación de CMES: {e}")
            if intento < max_reintentos - 1:
                logging.warning(
                    f"Esperando {tiempo_espera} segundos antes de reintentar..."
                )
                time.sleep(tiempo_espera)
            else:
                logging.error(
                    "Se ha alcanzado el máximo de intentos. Revisar límites de tarifa."
                )
    logging.info(
        f"Consulta GPT - ejecución completada con éxito.Tiempo transcurrido: {tiempo_transcurrido} segundos"
    )  # Calcular el tiempo transcurrido
    respuesta_classifier = completion.choices[0].message.content
    escribir_archivo_txt(ruta_salida_classifier_txt, respuesta_classifier)

    try:
        # Intentar cargar la respuesta como JSON
        respuesta_json_classifier = json.loads(respuesta_classifier)

        # Intentar validar con Pydantic
        respuesta_obj_classifier = Classifier(**respuesta_json_classifier)

        print(f"Validación extracción classifier exitosa.")

        tipoDocumento = respuesta_obj_classifier.Tipo
        print(f"Tipo documento detectado: {tipoDocumento}")

    except json.JSONDecodeError as e:
        raise ErrorDecodificacionJSON(ruta_salida_classifier_txt, str(e))

    except ValidationError as e:
        raise ValidationError(ruta_salida_classifier_txt, str(e))

    tokens_respuesta = completion.usage.completion_tokens
    tokens_prompt = completion.usage.prompt_tokens

    registrar_llamada_gpt(
        prompt=mensaje_classifier,
        completion=respuesta_classifier,
        tokens_entrada=tokens_prompt,
        tokens_salida=tokens_respuesta,
        nombrearchivo=archivo,
        nombre_modelo=deployment,
        tiempo_transcurrido=tiempo_transcurrido,
        tipoDocumento="CLASSIFIER",
        nombreProceso="CMES_Dispatcher",
        csv_ai_archivo=csv_ai_archivo,
    )

    return tipoDocumento, ruta_salida_classifier_txt


def extraccion_IA_por_TipoDoc(ruta_txt, tipoDocumento, csv_ai_archivo, config):

    (
        cliente,
        deployment,
        max_reintentos,
        tiempo_espera,
    ) = inicializar_Cliente_IA(config)

    dir_entrada = os.path.dirname(ruta_txt)
    archivo = os.path.basename(ruta_txt)  # Obtener el nombre del archivo
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]
    dir_salida = os.path.join(dir_entrada, "Responses")
    os.makedirs(dir_salida, exist_ok=True)  # Crear la carpeta si no existe
    ruta_txt_salida = os.path.join(dir_salida, f"{nombre_archivo_sin_txt}_response.txt")

    if not archivo.endswith(".txt"):
        raise TipoDocumentoInvalidoError(archivo)

    texto = leer_archivo_txt(ruta_txt)
    mensaje = construirPrompt(tipoDocumento, texto)
    clase = obtener_clase(tipoDocumento)

    for intento in range(max_reintentos):
        try:
            tiempo_inicio = time.time()
            completion = cliente.beta.chat.completions.parse(
                model=deployment,
                messages=mensaje,
                temperature=0,
                top_p=0.95,
                frequency_penalty=0,
                presence_penalty=0,
                stop=None,
                response_format=clase,
            )
            tiempo_fin = time.time()
            tiempo_transcurrido = round(
                tiempo_fin - tiempo_inicio, 2
            )  # Obtener tiempo transcurrido
            break
        except OpenAIError as e:
            print(f"Error en la extracción de IA: {e}")
            if intento < max_reintentos - 1:
                logging.warning(
                    f"Esperando {tiempo_espera} segundos antes de reintentar..."
                )
                time.sleep(tiempo_espera)
            else:
                logging.error(
                    "Se ha alcanzado el máximo de intentos. Revisar límites de tarifa."
                )
    logging.info(
        f"Consulta GPT - ejecución completada con éxito.Tiempo transcurrido: {tiempo_transcurrido} segundos"
    )  # Calcular el tiempo transcurrido
    texto_salido = completion.choices[0].message.content
    escribir_archivo_txt(ruta_txt_salida, texto_salido)

    try:
        respuesta_json = json.loads(texto_salido)
        validaciones_fallidas = []
        try:
            respuesta_obj = clase(**respuesta_json)  # Convertir a objeto Pydantic
            print(f" Validación Pydantic exitosa.")
            respuesta_dict = respuesta_obj.model_dump()

            buscar_y_validar_nif_cif(respuesta_dict, validaciones_fallidas)
            with open(ruta_txt_salida, "r+", encoding="utf-8") as f:
                f.seek(0)  # Volver al inicio del archivo
                json.dump(respuesta_dict, f, ensure_ascii=False, indent=4)
                f.truncate()

        except ValidationError as e:
            raise ErrorValidacion(ruta_txt_salida)

    except json.JSONDecodeError as e:
        raise ErrorDecodificacionJSON(ruta_txt_salida)

    tokens_respuesta = completion.usage.completion_tokens
    tokens_prompt = completion.usage.prompt_tokens

    registrar_llamada_gpt(
        prompt=mensaje,
        completion=texto_salido,
        tokens_entrada=tokens_prompt,
        tokens_salida=tokens_respuesta,
        nombrearchivo=archivo,
        nombre_modelo=deployment,
        tiempo_transcurrido=tiempo_transcurrido,
        tipoDocumento=tipoDocumento,
        nombreProceso="DocumentosEcoordina",
        csv_ai_archivo=csv_ai_archivo,
    )
    resultado = {"tipo": "Documento Tratado", "mensaje": str(ruta_txt_salida)}
    return json.dumps(resultado, ensure_ascii=False)


def extraccion_Contabilizacion(texto, csv_ai_archivo, config):

    (
        cliente,
        deployment,
        max_reintentos,
        tiempo_espera,
    ) = inicializar_Cliente_IA(config)

    mensaje = construirPrompt("Contabilizacion_Trans", texto)
    clase = obtener_clase("Contabilizacion_Trans")

    for intento in range(max_reintentos):
        try:
            tiempo_inicio = time.time()
            completion = cliente.beta.chat.completions.parse(
                model=deployment,
                messages=mensaje,
                temperature=0,
                top_p=0.95,
                frequency_penalty=0,
                presence_penalty=0,
                stop=None,
                response_format=clase,
            )
            tiempo_fin = time.time()
            tiempo_transcurrido = round(
                tiempo_fin - tiempo_inicio, 2
            )  # Obtener tiempo transcurrido
            break
        except OpenAIError as e:
            print(f"Error en la extracción de IA: {e}")
            if intento < max_reintentos - 1:
                logging.warning(
                    f"Esperando {tiempo_espera} segundos antes de reintentar..."
                )
                time.sleep(tiempo_espera)
            else:
                logging.error(
                    "Se ha alcanzado el máximo de intentos. Revisar límites de tarifa."
                )
    logging.info(
        f"Consulta GPT - ejecución completada con éxito.Tiempo transcurrido: {tiempo_transcurrido} segundos"
    )  # Calcular el tiempo transcurrido
    texto_salido = completion.choices[0].message.content

    respuesta_json = json.loads(texto_salido)

    try:
        respuesta_obj = clase(**respuesta_json)  # Validación y conversión
        print("Validación Pydantic exitosa.")
        respuesta_dict = respuesta_obj.model_dump()
    except Exception as e:
        print("Error en la validación:", e)

    tokens_respuesta = completion.usage.completion_tokens
    tokens_prompt = completion.usage.prompt_tokens

    registrar_llamada_gpt(
        prompt=mensaje,
        completion=texto_salido,
        tokens_entrada=tokens_prompt,
        tokens_salida=tokens_respuesta,
        nombrearchivo="Texto: " + texto,
        nombre_modelo=deployment,
        tiempo_transcurrido=tiempo_transcurrido,
        tipoDocumento="Contabilización transferencias",
        nombreProceso="Extracción por tipo documento",
        csv_ai_archivo=csv_ai_archivo,
    )

    resultado = {"tipo": "Documento Tratado:", "mensaje": respuesta_dict}
    return json.dumps(resultado, ensure_ascii=False)


def extraer_CMES(
    ruta_txt, tipoDocumento, csv_ai_archivo, ruta_salida_classifier_txt, config
):

    with open(ruta_salida_classifier_txt, "r", encoding="utf-8") as f:
        data = json.load(f)
        explicacion = data["Explicacion"]

    if tipoDocumento not in config.CMES_ADMITIDOS:
        raise TipoCMESInvalidoError(tipoDocumento, explicacion)

    (
        cliente,
        deployment,
        max_reintentos,
        tiempo_espera,
    ) = inicializar_Cliente_IA(config)

    dir_entrada = os.path.dirname(ruta_txt)
    archivo = os.path.basename(ruta_txt)  # Obtener el nombre del archivo
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]
    dir_salida = os.path.join(dir_entrada, "Responses")
    os.makedirs(dir_salida, exist_ok=True)  # Crear la carpeta si no existe
    ruta_txt_salida = os.path.join(dir_salida, f"{nombre_archivo_sin_txt}_response.txt")

    if not archivo.endswith(".txt"):
        raise TipoDocumentoInvalidoError(archivo)

    texto = leer_archivo_txt(ruta_txt)
    mensaje = construirPrompt(tipoDocumento, texto)

    for intento in range(max_reintentos):
        try:
            tiempo_inicio = time.time()
            completion = cliente.beta.chat.completions.parse(
                model=deployment,
                messages=mensaje,
                temperature=0,
                top_p=0.95,
                frequency_penalty=0,
                presence_penalty=0,
                stop=None,
                response_format=CMES,
            )
            tiempo_fin = time.time()
            tiempo_transcurrido = round(
                tiempo_fin - tiempo_inicio, 2
            )  # Obtener tiempo transcurrido
            break
        except OpenAIError as e:
            print(f"Error en la extracción de CMES: {e}")
            if intento < max_reintentos - 1:
                logging.warning(
                    f"Esperando {tiempo_espera} segundos antes de reintentar..."
                )
                time.sleep(tiempo_espera)
            else:
                logging.error(
                    "Se ha alcanzado el máximo de intentos. Revisar límites de tarifa."
                )
    logging.info(
        f"Consulta GPT - ejecución completada con éxito.Tiempo transcurrido: {tiempo_transcurrido} segundos"
    )  # Calcular el tiempo transcurrido
    texto_salido = completion.choices[0].message.content
    escribir_archivo_txt(ruta_txt_salida, texto_salido)

    try:
        respuesta_json = json.loads(texto_salido)
        validaciones_fallidas = []
        try:
            respuesta_obj = CMES(**respuesta_json)  # Convertir a objeto Pydantic
            print(f" Validación tipo CMES exitosa.")
            respuesta_dict = respuesta_obj.model_dump()
            buscar_y_validar_nif_cif(respuesta_dict, validaciones_fallidas)
            with open(ruta_txt_salida, "r+", encoding="utf-8") as f:
                f.seek(0)  # Volver al inicio del archivo
                json.dump(respuesta_dict, f, ensure_ascii=False, indent=4)
                f.truncate()
        except ValidationError as e:
            raise ErrorValidacion(ruta_txt_salida)

    except json.JSONDecodeError as e:
        raise ErrorDecodificacionJSON(ruta_txt_salida)

    tokens_respuesta = completion.usage.completion_tokens
    tokens_prompt = completion.usage.prompt_tokens

    registrar_llamada_gpt(
        prompt=mensaje,
        completion=texto_salido,
        tokens_entrada=tokens_prompt,
        tokens_salida=tokens_respuesta,
        nombrearchivo=archivo,
        nombre_modelo=deployment,
        tiempo_transcurrido=tiempo_transcurrido,
        tipoDocumento=tipoDocumento,
        nombreProceso="CMES_Dispatcher",
        csv_ai_archivo=csv_ai_archivo,
    )
    resultado = {
        "tipo": "CMEs válido ",
        "mensaje": [str(ruta_txt_salida), str(ruta_salida_classifier_txt)],
    }
    return json.dumps(resultado, ensure_ascii=False)


def clasificador_Ecoordina(
    tipo, ruta_txt, csv_ai_archivo, config, ruta_csv, ruta_responses
):

    cliente, deployment, max_reintentos, tiempo_espera = inicializar_Cliente_IA(config)

    archivo = os.path.basename(ruta_txt)  # Obtener el nombre del archivo
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]
    nombre_carpeta_documento = construir_nombre_carpeta_documento(
        nombre_archivo_sin_txt, tipo
    )
    carpeta_documento = os.path.join(ruta_responses, nombre_carpeta_documento)
    carpeta_documento_legacy = os.path.join(ruta_responses, nombre_archivo_sin_txt)
    if os.path.exists(carpeta_documento_legacy) and not os.path.exists(
        carpeta_documento
    ):
        try:
            shutil.move(carpeta_documento_legacy, carpeta_documento)
        except OSError:
            pass

    dir_responses = os.path.join(carpeta_documento, "Responses")
    os.makedirs(dir_responses, exist_ok=True)  # Crear la carpeta si no existe

    ruta_salida_classifier_txt = os.path.join(dir_responses, "classifier_response.txt")
    ruta_legacy_classifier = os.path.join(
        dir_responses, f"{nombre_archivo_sin_txt}_classifier_response.txt"
    )
    if os.path.exists(ruta_legacy_classifier) and not os.path.exists(
        ruta_salida_classifier_txt
    ):
        os.replace(ruta_legacy_classifier, ruta_salida_classifier_txt)

    if not archivo.endswith(".txt"):
        raise TipoDocumentoInvalidoError(archivo)

    texto = leer_archivo_txt(ruta_txt)
    mensaje_classifier = construirPrompt_ValEcoordina(tipo, texto)
    print(f"Detectando tipo de documento para {archivo}...")

    for intento in range(max_reintentos):
        try:
            tiempo_inicio = time.time()
            completion = cliente.beta.chat.completions.parse(
                model=deployment,
                messages=mensaje_classifier,
                temperature=0,
                top_p=0.95,
                frequency_penalty=0,
                presence_penalty=0,
                stop=None,
                response_format=Classifier,
            )
            tiempo_fin = time.time()
            tiempo_transcurrido = round(
                tiempo_fin - tiempo_inicio, 2
            )  # Obtener tiempo transcurrido
            break
        except OpenAIError as e:
            print(f"Error en la clasificación de CMES: {e}")
            if intento < max_reintentos - 1:
                logging.warning(
                    f"Esperando {tiempo_espera} segundos antes de reintentar..."
                )
                time.sleep(tiempo_espera)
            else:
                logging.error(
                    "Se ha alcanzado el máximo de intentos. Revisar límites de tarifa."
                )
    logging.info(
        f"Consulta GPT - ejecución completada con éxito.Tiempo transcurrido: {tiempo_transcurrido} segundos"
    )  # Calcular el tiempo transcurrido
    respuesta_classifier = completion.choices[0].message.content
    escribir_archivo_txt(ruta_salida_classifier_txt, respuesta_classifier)

    try:
        # Intentar cargar la respuesta como JSON
        respuesta_json_classifier = json.loads(respuesta_classifier)

        # Intentar validar con Pydantic
        respuesta_obj_classifier = Classifier(**respuesta_json_classifier)

        print(f"Validación extracción classifier exitosa.")

        tipoDocumento = respuesta_obj_classifier.Tipo
        print(f"Tipo documento detectado: {tipoDocumento}")

    except json.JSONDecodeError as e:
        raise ErrorDecodificacionJSON(ruta_salida_classifier_txt, str(e))

    except ValidationError as e:
        raise ValidationError(ruta_salida_classifier_txt, str(e))

    tokens_respuesta = completion.usage.completion_tokens
    tokens_prompt = completion.usage.prompt_tokens

    registrar_llamada_gpt(
        prompt=mensaje_classifier,
        completion=respuesta_classifier,
        tokens_entrada=tokens_prompt,
        tokens_salida=tokens_respuesta,
        nombrearchivo=archivo,
        nombre_modelo=deployment,
        tiempo_transcurrido=tiempo_transcurrido,
        tipoDocumento="CLASSIFIER",
        nombreProceso=tipo,
        csv_ai_archivo=csv_ai_archivo,
    )

    return tipoDocumento, ruta_salida_classifier_txt, dir_responses


def extraccion_Ecoordina(ruta_txt, tipo, csv_ai_archivo, config, ruta_responses):

    (
        cliente,
        deployment,
        max_reintentos,
        tiempo_espera,
    ) = inicializar_Cliente_IA(config)

    texto = leer_archivo_txt(ruta_txt)

    mensaje = construirPrompt_ValEcoordina(tipo, texto)
    clase = obtener_clase(tipo)

    archivo = os.path.basename(ruta_txt)  # Obtener el nombre del archivo
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]

    os.makedirs(ruta_responses, exist_ok=True)  # Asegurar carpeta de respuestas
    ruta_txt_salida = os.path.join(ruta_responses, "response.txt")
    ruta_legacy_response = os.path.join(
        ruta_responses, f"{nombre_archivo_sin_txt}_response.txt"
    )
    if os.path.exists(ruta_legacy_response) and not os.path.exists(ruta_txt_salida):
        os.replace(ruta_legacy_response, ruta_txt_salida)

    for intento in range(max_reintentos):
        try:
            tiempo_inicio = time.time()
            completion = cliente.beta.chat.completions.parse(
                model=deployment,
                messages=mensaje,
                temperature=0,
                top_p=0.95,
                frequency_penalty=0,
                presence_penalty=0,
                stop=None,
                response_format=clase,
            )
            tiempo_fin = time.time()
            tiempo_transcurrido = round(
                tiempo_fin - tiempo_inicio, 2
            )  # Obtener tiempo transcurrido
            break
        except OpenAIError as e:
            print(f"Error en la extraccion de IA: {e}")
            if intento < max_reintentos - 1:
                logging.warning(
                    f"Esperando {tiempo_espera} segundos antes de reintentar..."
                )
                time.sleep(tiempo_espera)
            else:
                logging.error(
                    "Se ha alcanzado el maximo de intentos. Revisar limites de tarifa."
                )
    logging.info(
        f"Consulta GPT - ejecucion completada con exito.Tiempo transcurrido: {tiempo_transcurrido} segundos"
    )  # Calcular el tiempo transcurrido
    texto_salido = completion.choices[0].message.content

    escribir_archivo_txt(ruta_txt_salida, texto_salido)

    try:
        respuesta_json = json.loads(texto_salido)
        validaciones_fallidas = []
        try:
            respuesta_obj = clase(**respuesta_json)  # Convertir a objeto Pydantic
            print(f" Extracción tipo {tipo} exitosa.")
            respuesta_dict = respuesta_obj.model_dump()

            with open(ruta_txt_salida, "r+", encoding="utf-8") as f:
                f.seek(0)  # Volver al inicio del archivo
                json.dump(respuesta_dict, f, ensure_ascii=False, indent=4)
                f.truncate()
        except ValidationError as e:
            raise ErrorValidacion(ruta_txt_salida)

    except json.JSONDecodeError as e:
        raise ErrorDecodificacionJSON(ruta_txt_salida)

    tokens_respuesta = completion.usage.completion_tokens
    tokens_prompt = completion.usage.prompt_tokens

    registrar_llamada_gpt(
        prompt=mensaje,
        completion=texto_salido,
        tokens_entrada=tokens_prompt,
        tokens_salida=tokens_respuesta,
        nombrearchivo="Texto: " + texto,
        nombre_modelo=deployment,
        tiempo_transcurrido=tiempo_transcurrido,
        tipoDocumento=tipo,
        nombreProceso="Extracción " + tipo,
        csv_ai_archivo=csv_ai_archivo,
    )
    resultado = {"tipo": "Contenido extraido: ", "mensaje": str(ruta_txt_salida)}

    return ruta_txt_salida


def validacion_RNT_ALTA(
    ruta_txt,
    ruta_extraccion,
    tipo,
    NombreEmpresa,
    CIFEmpresa,
    CIFTrabajador,
    ruta_responses,
):
    """
    Valida documentos de tipo RNT o ALTA basados en JSON de extraccion.
    """
    causas = []
    fecha_emision = None

    archivo = os.path.basename(ruta_txt)
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]

    os.makedirs(ruta_responses, exist_ok=True)
    ruta_txt_salida = os.path.join(ruta_responses, "validacion.txt")
    ruta_legacy_validacion = os.path.join(
        ruta_responses, f"{nombre_archivo_sin_txt}_Validacion.txt"
    )
    if os.path.exists(ruta_legacy_validacion) and not os.path.exists(ruta_txt_salida):
        os.replace(ruta_legacy_validacion, ruta_txt_salida)

    # Leer el JSON de la extraccion
    with open(ruta_extraccion, "r", encoding="utf-8") as f:
        datos_extraccion = json.load(f)

    if tipo == "RNT":
        periodo_liquidacion = datos_extraccion.get("Periodo_Liquidacion", "")
        if not isinstance(periodo_liquidacion, str):
            periodo_liquidacion = ""
        periodo_liquidacion = periodo_liquidacion.strip()

        if not periodo_liquidacion:
            causas.append("Periodo de liquidacion no encontrado en el documento")
        else:
            match_periodo = re.match(
                r"^(\d{2})/(\d{4})-(\d{2})/(\d{4})$", periodo_liquidacion
            )
            if not match_periodo:
                causas.append("Periodo de liquidacion con formato invalido")
            else:
                mes, anio = match_periodo.group(1), match_periodo.group(2)
                fecha_emision = f"01/{mes}/{anio}"

        if not contiene(datos_extraccion.get("Codigo_Empresario"), CIFEmpresa):
            causas.append(
                f"CIF de la Empresa: {CIFEmpresa} no encontrado en documento {tipo}"
            )
        if not any(
            contiene(t.get("IPF", ""), CIFTrabajador)
            for t in datos_extraccion.get("Trabajadores", [])
        ):
            causas.append(
                f"CIF del Trabajador: {CIFTrabajador} no encontrado en documento {tipo}"
            )

    elif tipo == "ALTA":
        fecha_alta = datos_extraccion.get("Fecha_Alta", "")
        if not isinstance(fecha_alta, str):
            fecha_alta = ""
        fecha_alta = fecha_alta.strip()

        if not fecha_alta:
            causas.append("Fecha de alta no encontrada en el documento")
        else:
            try:
                fecha_alta_dt = datetime.strptime(fecha_alta, "%d/%m/%Y")
                fecha_emision = fecha_alta_dt.replace(day=1).strftime("%d/%m/%Y")
            except ValueError:
                causas.append("Fecha de alta con formato invalido")

        if not coincide_nombre(
            datos_extraccion.get("Nombre_Empresa"), NombreEmpresa, umbral=0.88
        ):
            causas.append(
                f"Nombre de la Empresa: {NombreEmpresa} no encontrado en documento {tipo}"
            )
        if not contiene(datos_extraccion.get("CIF_Trabajador", ""), CIFTrabajador):
            causas.append(
                f"CIF del Trabajador: {CIFTrabajador} no encontrado en documento {tipo}"
            )

    # Construccion del resultado
    if causas:
        resultado = {
            "tipo": "NO VALIDO",
            "FechaEmision": None,
            "mensaje": " | ".join(causas),
        }
    else:
        resultado = {
            "tipo": "VALIDO",
            "FechaEmision": fecha_emision,
            "mensaje": f"Documento {tipo} validado",
        }

    with open(ruta_txt_salida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=4)

    return resultado


def validacion_APTOS_MEDICOS(
    ruta_txt, ruta_extraccion, nif_trabajador_esperado, ruta_responses
):
    """
    Valida el resultado de extracción de un certificado de aptitud médica.
    """
    causas = []
    fecha_emision = None

    archivo = os.path.basename(ruta_txt)
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]

    os.makedirs(ruta_responses, exist_ok=True)
    ruta_txt_salida = os.path.join(ruta_responses, "validacion.txt")
    ruta_legacy_validacion = os.path.join(
        ruta_responses, f"{nombre_archivo_sin_txt}_Validacion.txt"
    )
    if os.path.exists(ruta_legacy_validacion) and not os.path.exists(ruta_txt_salida):
        os.replace(ruta_legacy_validacion, ruta_txt_salida)

    with open(ruta_extraccion, "r", encoding="utf-8") as f:
        datos_extraccion = json.load(f)

    estado = (datos_extraccion.get("estado") or "").strip().upper()
    if "APTO" not in estado:
        causas.append("Estado del reconocimiento distinto de APTO")

    if not _es_valor_afirmativo(datos_extraccion.get("medicoEspecialista")):
        causas.append(
            "Medico no identificado como especialista en medicina del trabajo"
        )

    numero_colegiado = (datos_extraccion.get("numeroColegiado") or "").strip()
    if not numero_colegiado:
        causas.append("Numero de colegiado no informado")

    nombre_colegiado = (datos_extraccion.get("nombreColegiado") or "").strip()
    if not nombre_colegiado:
        causas.append("Nombre del colegiado no informado")

    nif_extraido = (datos_extraccion.get("NIFTrabajador") or "").strip().upper()
    nif_esperado = (nif_trabajador_esperado or "").strip().upper()

    if not nif_extraido:
        causas.append("NIF del trabajador no extraido del documento")
    elif not nif_esperado:
        causas.append("NIF del trabajador no proporcionado en Ecoordina")
    elif not contiene(nif_extraido, nif_esperado):
        causas.append(
            f"NIF del trabajador no coincide con el obtenido de Ecoordina ({nif_esperado} != {nif_extraido})"
        )

    if causas:
        resultado = {
            "tipo": "NO VALIDO",
            "FechaEmision": fecha_emision,
            "mensaje": " | ".join(causas),
        }
    else:
        resultado = {
            "tipo": "VALIDO",
            "FechaEmision": fecha_emision,
            "mensaje": "Documento APTOS_MEDICOS validado",
        }

    with open(ruta_txt_salida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=4)

    return resultado


def validacion_CERTIFICADOS_SS(ruta_txt, ruta_extraccion, CIFEmpresa, ruta_responses):
    """
    Valida el resultado de extracción de un certificado de la Seguridad Social.
    """
    causas = []
    fecha_emision = None

    archivo = os.path.basename(ruta_txt)
    nombre_archivo_sin_txt = os.path.splitext(archivo)[0]

    os.makedirs(ruta_responses, exist_ok=True)
    ruta_txt_salida = os.path.join(ruta_responses, "validacion.txt")
    ruta_legacy_validacion = os.path.join(
        ruta_responses, f"{nombre_archivo_sin_txt}_Validacion.txt"
    )
    if os.path.exists(ruta_legacy_validacion) and not os.path.exists(ruta_txt_salida):
        os.replace(ruta_legacy_validacion, ruta_txt_salida)

    with open(ruta_extraccion, "r", encoding="utf-8") as f:
        datos_extraccion = json.load(f)

    if not _es_valor_afirmativo(datos_extraccion.get("Certificacion")):
        causas.append("Certificacion distinta de true")

    nif_extraido = (datos_extraccion.get("NIF") or "").strip().upper()
    nif_parametro = (CIFEmpresa or "").strip().upper()
    if not nif_extraido:
        causas.append("NIF de la empresa no encontrado en documento")
    elif not nif_parametro:
        causas.append("NIF de la empresa no proporcionado en Ecoordina")
    elif not contiene(nif_extraido, nif_parametro):
        causas.append(
            f"NIF de la empresa no coincide con el obtenido de Ecoordina ({nif_parametro} != {nif_extraido})"
        )

    fecha_documento_raw = (datos_extraccion.get("fechaDocumento") or "").strip()
    if not fecha_documento_raw:
        causas.append("fechaDocumento no informada")
    else:
        try:
            fecha_documento = datetime.strptime(fecha_documento_raw, "%d/%m/%Y")
            fecha_emision = fecha_documento.replace(day=1).strftime("%d/%m/%Y")
        except ValueError:
            causas.append("fechaDocumento con formato invalido")

    if causas:
        resultado = {
            "tipo": "NO VALIDO",
            "FechaEmision": fecha_emision,
            "mensaje": " | ".join(causas),
        }
    else:
        resultado = {
            "tipo": "VALIDO",
            "FechaEmision": fecha_emision,
            "mensaje": "Certificado SS validado",
        }

    with open(ruta_txt_salida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=4)

    return resultado
