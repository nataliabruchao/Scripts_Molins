from helper_main import *
from helper_ocr import *
from helper_IA import *
from clase_config import Config


def main(
    ruta_pdf, ruta_csv, ruta_responses, CMES_admitidos_entrada, Credenciales_entrada
):
    try:

        config = Config(
            ruta_pdf,
            ruta_csv,
            ruta_responses,
            list(CMES_admitidos_entrada),
            "",
            list(Credenciales_entrada),
        )

        # -------------------- 1. PREPROCESAMIENTO DEL DOCUMENTO PDF --------------------

        preprocesamiento_pdf(config.ruta_pdf)

        # -------------------- 2. TRANSFORMACIÓN DE .PDF A .TXT USANDO OCR DE AZURE --------------------

        ruta_txt = procesamiento_pdf_con_ocr(
            config.ruta_pdf, config.OCR_CSV_ARCHIVO, config
        )

        # -------------------- 3. CLASIFICACIÓN CMES COMO VÁLIDOS O EXCLUIDOS --------------------

        tipo_CMES, ruta_json_classifier = clasificador_CMES(
            ruta_txt, config.AI_CSV_ARCHIVO, config
        )

        # -------------------- 4. EXTRACCIÓN INFORMACIÓN CMES CON IA --------------------

        output = extraer_CMES(
            ruta_txt, tipo_CMES, config.AI_CSV_ARCHIVO, ruta_json_classifier, config
        )

        return output

    except Exception as e:
        output = manejar_excepcion(e)
        return output


if __name__ == "__main__":

    ruta_pdf = r"C:\Users\HL292PH\Downloads\pruebas20_10\document.pdf"

    ruta_csv = r"C:\Users\HL292PH\Downloads\pruebas20_10"
    ruta_responses = ruta_csv

    CMES_admitidos_entrada = ["CMES_Santander", "CMES_Sabadell", "CMES_BBVA"]

    Credenciales_entrada = [
        "azure",  # [0] API_TYPE
        "https://swcdoai481aoa01.openai.azure.com",  # [1] API_BASE
        "2024-08-01-preview",  # [2] API_VERSION
        "e0296eea31614a82b4e3fd42f1aacdbb",  # [3] API_KEY
        "gpt-4o-2024-08-06",  # [4] AZURE_OPENAI_DEPLOYMENT
        45,  # [5] GPT_TIMEOUT_TIME_LIMIT_SECONDS
        3,  # [6] GPT_MAX_RETRIES
        "https://westeurope.api.cognitive.microsoft.com/",  # [7] AZURE_FORMRECOGNIZER_ENDPOINT
        "9624755e45a84addb64a5322d8c99340",  # [8] AZURE_FORMRECOGNIZER_API_KEY_1
    ]

    output = main(
        ruta_pdf, ruta_csv, ruta_responses, CMES_admitidos_entrada, Credenciales_entrada
    )
    print(output)
