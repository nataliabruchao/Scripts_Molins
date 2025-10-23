import re
import logging

def buscar_y_validar_nif_cif(obj, validaciones_fallidas):
    """
    Busca en un objeto JSON si existen los campos 'CIF', 'NIF', 'NIFAvalado', 'NIFTrabajador' o 'NIFBeneficiario',
    los valida y agrega 'motivo_error' en el mismo nivel (solo si alguno de esos campos existe).
    """
    if isinstance(obj, dict):
        claves_objetivo = ["CIF", "NIF", "NIFAvalado", "NIFTrabajador", "NIFBeneficiario"]
        hay_clave_relevante = any(clave in obj for clave in claves_objetivo)

        if hay_clave_relevante:
            for clave in claves_objetivo:
                if clave in obj:
                    obj[clave], validaciones_fallidas = validar_documento(obj[clave], clave, validaciones_fallidas)

            motivo_error = "; ".join([error[0] if isinstance(error, tuple) else error for error in validaciones_fallidas])
            obj["motivo_error"] = motivo_error if motivo_error else ""

        for key, value in obj.items():
            if key != "facturas":
                buscar_y_validar_nif_cif(value, validaciones_fallidas)

    elif isinstance(obj, list):
        for item in obj:
            buscar_y_validar_nif_cif(item, validaciones_fallidas)

    #2. VALIDAR DOCUMENTO
    #2.1. Validar formato documento
def validar_documento(documento,campo:str,validaciones_fallidas:list,booltrydocumento:bool = False):
    """
    Valida el formato de un documento (CIF, NIF, NIE, o Pasaporte) y lo limpia.

    Args:
        documento (str): Documento a validar y limpiar.
        campo (str): Nombre del campo asociado al documento, utilizado para registrar fallos.

    Returns:
        str or None: El documento validado si es correcto, o None si el formato es inválido o el documento no tiene valor.
    """
    try:
        logging.info(f"Iniciada validacion de documento {campo} - {documento}")
        # Verificar si el documento tiene un valor
        opciones_invalidas = ["", "None", None, "N/A", "Desconocido"]
        if documento in opciones_invalidas:
            logging.info("Documento no identificado")
            return "",validaciones_fallidas  # Terminar la función sin hacer nada si el documento no tiene valor
        
        retry=False
        documento = limpiar_documento(documento)  #Limpiar documento

        # Validación CIF
        if re.match(r"^[A-HJ-NP-SUVW][0-9]{7}[0-9A-J]$", documento):  # Validar formato CIF
            return validar_cif(documento,campo,validaciones_fallidas)
        # Validación NIF
        # Validación NIF/DNI (comparten el mismo formato)
        elif re.match(r"^[0-9]{8}[A-Z]$", documento):  # Validar formato NIF/DNI  # noqa: RET505
            return validar_nif_dni(documento,campo,validaciones_fallidas)
        # Validación NIE
        elif re.match(r"^[XYZ][0-9]{7}[A-Z]$", documento):  # Validar formato NIE
            return validar_nie(documento,campo,validaciones_fallidas)
        else:
            validaciones_fallidas.append((f"El documento '{documento}' no tiene un formato válido."))
            return documento, validaciones_fallidas
    except Exception as e:
                raise e from e
    

    #2.1.1 Limpiar documento
def limpiar_documento(documento):
    """
    Limpia un documento eliminando caracteres no deseados y formateándolo.

    Args:
        documento (str): Documento a limpiar.

    Returns:
        str: Documento limpiado, en mayúsculas y sin espacios, guiones ni caracteres no alfanuméricos.
    """
    try:
        # Convertir a mayúsculas y eliminar espacios
        documento = documento.upper().replace(" ", "")
        # Eliminar guiones y otros caracteres no deseados
        documento = re.sub(r"[^A-Z0-9]", "", documento)
        # Eliminar el prefijo 'ES' si está presente
        if documento.startswith("ES"):
            documento = documento[2:]
        if documento.startswith(("CIF", "NIF","NIE")):
            documento = documento[3:]
        return documento
    except Exception as e:
        raise e from e  


        # 2.2. Función para validar CIF
def validar_cif(cif,campo:str,validaciones_fallidas:list):
    """
    Valida el formato y el dígito de control de un CIF.

    Args:
        cif (str): El CIF a validar.
        campo (str): El nombre del campo asociado al CIF.

    Returns:
        bool: True si el CIF es válido, None si no es válido o en caso de error.
    
    Raises:
        ValueError: Si el CIF no comienza con una letra válida.
        ValidacionesFormatoCIFError: Si ocurre un error durante la validación.
    """
    try:
        letras = "ABCDEFGHJKLMNPQRSUVW"
        if cif[0] not in letras:
            validaciones_fallidas.append(f"El documento '{cif}' no tiene un formato válido.")
            return cif,validaciones_fallidas  
        
        # Pesos usados en el cálculo
        pesos = [2, 1, 2, 1, 2, 1, 2]
        suma = 0
        # Cálculo de suma de productos
        for i in range(7):
            producto = int(cif[i + 1]) * pesos[i]
            suma += producto // 10 + producto % 10  # Sumar decenas y unidades
        # Obtener el dígito de control
        control = (10 - suma % 10) % 10
        if cif[-1].isdigit():  # Si el dígito de control es numérico
            if int(cif[-1]) == control:
                logging.info(f'Validacion - Identificado el documento "{cif}" como un CIF válido')
                return cif,validaciones_fallidas
            else:  # noqa: RET505
                # CIF no válido
                validaciones_fallidas.append(("validar_cif",campo, str(cif)))
                return cif,validaciones_fallidas     
        else:  # Si el dígito de control es una letra
            if chr(64 + control) == cif[-1]:
                logging.info(f'Validacion - Identificado el documento "{cif}" como un CIF válido')
                return cif,validaciones_fallidas
            else:  # noqa: RET505
                # CIF no válido
                validaciones_fallidas.append(f"El documento '{cif}' no tiene un formato válido.")
                return cif,validaciones_fallidas
            
    except Exception as e:
        raise e from e

    # 2.3. Función para validar NIF/DNI (comparten el mismo cálculo de letra)
def validar_nif_dni(nif_dni,campo:str,validaciones_fallidas:list):
    """
    Valida el formato y el dígito de control de un NIF/DNI.

    Args:
        nif_dni (str): El NIF o DNI a validar.
        campo (str): El nombre del campo asociado al NIF/DNI.

    Returns:
        bool: True si el NIF/DNI es válido, None si no es válido o en caso de error.

    Raises:
        ValidacionesFormatoNIFError: Si ocurre un error durante la validación.
    """
    try:
        letras = "TRWAGMYFPDXBNJZSQVHLCKE"
        numero = int(nif_dni[:-1])
        letra = nif_dni[-1]
        if letras[numero % 23] == letra:
            logging.info(f'Validacion - Identificado el documento "{nif_dni}" como un NIF/DNI válido') 
            return nif_dni,validaciones_fallidas
        else:  # noqa: RET505
                # NIF/DNI no válido
                validaciones_fallidas.append(f"El documento '{nif_dni}' no tiene un formato válido.")
                return nif_dni,validaciones_fallidas
        
    except Exception as e:
        raise e from e
    
    # 2.4. Función para validar NIE
def validar_nie(nie,campo:str,validaciones_fallidas:list):
    """
    Valida el formato y el dígito de control de un NIE.

    Args:
        nie (str): El NIE a validar.
        campo (str): El nombre del campo asociado al NIE.

    Returns:
        bool: True si el NIE es válido, None si no es válido o en caso de error.

    Raises:
        ValidacionesFormatoNIEError: Si ocurre un error durante la validación.
    """
    try:
        # Reemplazar la letra inicial por el número correspondiente
        if nie[0] == "X":
            numero = "0" + nie[1:-1]
        elif nie[0] == "Y":
            numero = "1" + nie[1:-1]
        elif nie[0] == "Z":
            numero = "2" + nie[1:-1]
        # Obtener la letra correspondiente
        letras = "TRWAGMYFPDXBNJZSQVHLCKE"
        letra_calculada = letras[int(numero) % 23]
        if letra_calculada == nie[-1]:
            logging.info(f'Identificado el documento "{nie}" como un NIE válido')
            return nie,validaciones_fallidas
        else:   # noqa: RET505
                # NIE no válido
                validaciones_fallidas.append(f"El documento '{nie}' no tiene un formato válido.")
                return nie,validaciones_fallidas
    except Exception as e:
        raise e from e

    # 2.5. Función para validar Pasaporte
def validar_pasaporte(pasaporte,campo:str,validaciones_fallidas:list):
    """
    Valida el formato de un pasaporte.

    Args:
        pasaporte (str): El pasaporte a validar.
        campo (str): El nombre del campo asociado al pasaporte.

    Returns:
        bool: True si el pasaporte es válido, None si no es válido o en caso de error.

    Raises:
        ValidacionesFormatoPasaporteError: Si ocurre un error durante la validación.
    """
    try:
        # Regla simple: que tenga entre 6 y 9 caracteres alfanuméricos
        if re.match(r"^[A-Z0-9]{6,9}$", pasaporte):
            logging.info(f'Identificado el documento "{pasaporte}" como un pasaporte válido')
            return pasaporte,validaciones_fallidas
        else:   # noqa: RET505
                # Pasaporte no válido
                validaciones_fallidas.append(f"El documento '{pasaporte}' no tiene un formato válido.")
                return pasaporte,validaciones_fallidas
                     
    except Exception as e:
        raise e from e