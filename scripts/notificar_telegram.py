import os
import sys
import yaml
import requests

# 1. Obtenemos las credenciales desde los secretos de GitHub
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

if not BOT_TOKEN or not CHAT_ID:
    print("❌ ERROR: Faltan las variables de entorno TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID.")
    sys.exit(1)

def formatear_precio(valor, moneda="ARS"):
    """Formatea un número como moneda local (ej: $ 510.000)."""
    try:
        valor_formateado = f"{int(valor):,}".replace(",", ".")
        return f"$ {valor_formateado} {moneda}"
    except Exception:
        return f"${valor} {moneda}"

def parsear_markdown(ruta_archivo):
    """Extrae el YAML frontmatter de un archivo Markdown de oferta."""
    if not os.path.exists(ruta_archivo):
        print(f"⚠️ El archivo {ruta_archivo} no existe.")
        return None

    with open(ruta_archivo, "r", encoding="utf-8") as f:
        contenido = f.read()

    partes = contenido.split("---")
    if len(partes) < 3:
        print(f"⚠️ El archivo {ruta_archivo} no contiene un frontmatter YAML válido.")
        return None

    yaml_texto = partes[1]
    try:
        data = yaml.safe_load(yaml_texto)
        return data
    except Exception as e:
        print(f"❌ Error al parsear YAML en {ruta_archivo}: {e}")
        return None

def enviar_a_telegram(data, slug_archivo):
    """Arma el mensaje y lo despacha al canal de Telegram."""
    titulo = data.get("titulo", "Nueva oferta disponible")
    tienda = data.get("tienda", "Tienda online")
    precio_actual = data.get("precioActual", 0)
    precio_anterior = data.get("precioAnterior")
    moneda = data.get("moneda", "ARS")
    cuotas = data.get("cuotas")
    categoria = data.get("categoria", "Audio").upper()
    link_tienda = data.get("enlaceAfiliado", "https://djmarket.netlify.app")
    imagen = data.get("imagen")
    slug = data.get("slug") or slug_archivo

    url_portal = f"https://djmarket.netlify.app/ofertas/{slug}"

    # Cálculo de descuento
    texto_precio = f"💰 <b>Precio:</b> {formatear_precio(precio_actual, moneda)}"
    if precio_anterior and precio_anterior > precio_actual:
        descuento = round(((precio_anterior - precio_actual) / precio_anterior) * 100)
        texto_precio += f" <s>{formatear_precio(precio_anterior, moneda)}</s> <b>(-{descuento}% OFF)</b>"

    # Estructura del mensaje en HTML
    mensaje = (
        f"🚨 <b>¡NUEVA GANGA EN DJMARKET!</b> 🎛️\n\n"
        f"🎧 <b>{titulo}</b>\n\n"
        f"🏷 <b>Categoría:</b> #{categoria}\n"
        f"🏪 <b>Tienda:</b> {tienda}\n"
        f"{texto_precio}\n"
    )

    if cuotas:
        mensaje += f"💳 <b>Financiación:</b> <i>{cuotas}</i>\n"

    mensaje += "\n👇 <i>Aprovechá la oferta antes de que se agote o cambie de precio:</i>"

    # Botones interactivos al pie de la publicación
    botones = {
        "inline_keyboard": [
            [
                {"text": "🛒 Ir a la Tienda a Comprar", "url": link_tienda},
            ],
            [
                {"text": "🔍 Ver ficha técnica en djmarket", "url": url_portal}
            ]
        ]
    }

    endpoint_foto = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    payload_foto = {
        "chat_id": CHAT_ID,
        "photo": imagen,
        "caption": mensaje,
        "parse_mode": "HTML",
        "reply_markup": botones
    }

    print(f"📤 Enviando notificación para: {titulo}...")

    # Intentamos enviar con foto; si la URL de la imagen falla, enviamos mensaje de texto
    try:
        resp = requests.post(endpoint_foto, json=payload_foto, timeout=15)
        if resp.status_code == 200:
            print("✅ Notificación enviada con éxito con foto a Telegram.")
            return True
        else:
            print(f"⚠️ Falló el envío con foto ({resp.text}). Intentando como mensaje simple...")
    except Exception as err:
        print(f"⚠️ Error de conexión al enviar foto: {err}. Intentando mensaje de texto...")

    endpoint_texto = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload_texto = {
        "chat_id": CHAT_ID,
        "text": mensaje,
        "parse_mode": "HTML",
        "reply_markup": botones,
        "disable_web_page_preview": False
    }

    resp_txt = requests.post(endpoint_texto, json=payload_texto, timeout=15)
    if resp_txt.status_code == 200:
        print("✅ Notificación enviada con éxito como texto a Telegram.")
        return True
    else:
        print(f"❌ Error al enviar mensaje a Telegram: {resp_txt.status_code} - {resp_txt.text}")
        return False

def main():
    archivos = sys.argv[1:]

    # Si no se pasan archivos por argumento, tomamos la oferta más reciente por defecto
    if not archivos:
        carpeta_ofertas = os.path.join("src", "content", "ofertas")
        if os.path.exists(carpeta_ofertas):
            todos = [os.path.join(carpeta_ofertas, f) for f in os.listdir(carpeta_ofertas) if f.endswith(".md")]
            if todos:
                todos.sort(key=os.path.getmtime, reverse=True)
                archivos = [todos[0]]

    if not archivos:
        print("ℹ️ No se encontraron archivos para procesar.")
        return

    for ruta in archivos:
        print(f"📄 Procesando oferta: {ruta}")
        datos = parsear_markdown(ruta)
        if datos and datos.get("activa", True):
            nombre_archivo = os.path.splitext(os.path.basename(ruta))[0]
            enviar_a_telegram(datos, nombre_archivo)
        else:
            print(f"ℹ️ Oferta ignorada (inactiva o datos vacíos): {ruta}")

if __name__ == "__main__":
    main()