import base64
import hashlib
import hmac
import json
import os
import secrets
import time

import requests

import base64
import hashlib
import hmac


def firmar(texto, clave_secreta):
    # Calcula la firma HMAC-SHA256 con la clave secreta de Rapyd.
    firma_hex = hmac.new(
        clave_secreta.encode("utf-8"),
        texto.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    # Rapyd espera el texto hexadecimal codificado en Base64.
    return base64.b64encode(firma_hex.encode("ascii")).decode("ascii")


def crear_checkout(pago, url_regreso):
    access_key = os.environ["RAPYD_ACCESS_KEY"]
    secret_key = os.environ["RAPYD_SECRET_KEY"]
    ruta = "/v1/checkout"

    # Son los mismos valores que ya existen en tu modelo Pago.
    categorias = {
        "TARJETA": "card",
        "TRANSFERENCIA": "bank_redirect",
    }

    datos = {
        "amount": format(pago.monto, ".2f"),
        "currency": "COP",
        "country": "CO",
        "merchant_reference_id": str(pago.referencia_rapyd),
        "payment_method_type_categories": [categorias[pago.metodo_pago]],
        "complete_payment_url": url_regreso,
        "error_payment_url": url_regreso,
    }

    cuerpo = json.dumps(datos, separators=(",", ":"))
    salt = secrets.token_hex(8)
    timestamp = str(int(time.time()))
    texto = f"post{ruta}{salt}{timestamp}{access_key}{secret_key}{cuerpo}"

    respuesta = requests.post(
        f"https://sandboxapi.rapyd.net{ruta}",
        data=cuerpo.encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "access_key": access_key,
            "salt": salt,
            "timestamp": timestamp,
            "signature": firmar(texto, secret_key),
            # Reintentar este mismo pago conserva la referencia del intento.
            "idempotency": str(pago.referencia_rapyd),
        },
        timeout=15,
    )
        # Diagnóstico local: muestra el resultado sin imprimir las claves ni la firma.
    try:
        estado_rapyd = respuesta.json().get("status", {})
    except ValueError:
        estado_rapyd = {}

    print(
        "Rapyd checkout:",
        "HTTP =", respuesta.status_code,
        "| estado =", estado_rapyd.get("status"),
        "| código =", estado_rapyd.get("error_code"),
        "| mensaje =", estado_rapyd.get("message"),
    )
    respuesta.raise_for_status()
    resultado = respuesta.json()

    if resultado.get("status", {}).get("status") != "SUCCESS":
        raise ValueError("Rapyd no pudo crear el checkout.")

    return resultado["data"]["redirect_url"]