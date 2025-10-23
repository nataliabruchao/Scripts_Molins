class Config:
    def __init__(
        self,
        ruta_pdf,
        ruta_csv,
        ruta_responses,
        CMES_admitidos_entrada,
        tipoDocumento,
        Credenciales_entrada,
    ):

        self.AZURE_OCR_ENDPOINT = Credenciales_entrada[
            7
        ]  # AZURE_FORMRECOGNIZER_ENDPOINT
        self.AZURE_OCR_KEY = Credenciales_entrada[8]  # AZURE_FORMRECOGNIZER_API_KEY_1

        self.AZURE_OPENAI_ENDPOINT = Credenciales_entrada[1]  # API_BASE
        self.AZURE_API_VERSION = Credenciales_entrada[2]  # API_VERSION
        self.AZURE_OPENAI_API_KEY = Credenciales_entrada[3]  # API_KEY
        self.AZURE_OPENAI_DEPLOYMENT = Credenciales_entrada[
            4
        ]  # AZURE_OPENAI_DEPLOYEMENT
        self.GPT_TIMEOUT_TIME_LIMIT_SECONDS = int(
            Credenciales_entrada[5]
        )  # GPT_TIMEOUT_TIME_LIMIT_SECONDS
        self.GPT_MAX_REINTENTOS = int(Credenciales_entrada[6])  # GPT_MAX_RETRIES

        self.CMES_ADMITIDOS = {
            "CMES_Santander": True,
            "CMES_BBVA": True,
            "CMES_Caixa": True,
            "CMES_Sabadell": True,
            "CMES_Ibercaja": True,
            "CMES_Deutsche": True,
            "CMES_Abanca": True,
            "CMES_Bankinter": True,
        }

        for cmes in self.CMES_ADMITIDOS:
            self.CMES_ADMITIDOS[cmes] = cmes in CMES_admitidos_entrada

        # Variables de instancia
        self.tipoDocumento = tipoDocumento
        self.ruta_pdf = ruta_pdf
        self.ruta_csv = ruta_csv
        self.ruta_responses = ruta_responses
        self.OCR_CSV_ARCHIVO = f"{self.ruta_csv}/CSV_OCR_FILE.csv"
        self.AI_CSV_ARCHIVO = f"{self.ruta_csv}/CSV_AI_FILE.csv"
