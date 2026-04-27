import os
import logging
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Token desde variable de entorno (configurar en Railway)
TELEGRAM_TOKEN = os.environ.get("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

FLAG_MAP = {
    "US": "🇺🇸", "CO": "🇨🇴", "MX": "🇲🇽", "BR": "🇧🇷", "AR": "🇦🇷",
    "ES": "🇪🇸", "GB": "🇬🇧", "DE": "🇩🇪", "FR": "🇫🇷", "IT": "🇮🇹",
    "CA": "🇨🇦", "AU": "🇦🇺", "JP": "🇯🇵", "CN": "🇨🇳", "IN": "🇮🇳",
}

# ✅ Lista de BINs especiales — agrega o quita los que quieras
BINS_ESPECIALES = ["448186","474638","489445","525983","484193","521311","419550","540695","526808","449744","590712","531920","458941","547130"]

# Mensaje único que se muestra para cualquier BIN especial
MENSAJE_ESPECIAL = "✅✅✅✅SE VUELA 3D✅✅✅✅"


def lookup_bin(bin_number: str) -> dict | None:
    """Consulta la API de binlist.net con el BIN dado."""
    try:
        response = requests.get(
            f"https://lookup.binlist.net/{bin_number}",
            headers={"Accept-Version": "3"},
            timeout=10,
        )
        if response.status_code == 200:
            return response.json()
        return None
    except requests.RequestException:
        return None


def format_response(data: dict, bin_number: str) -> str:
    """Formatea la respuesta de la API en un mensaje legible."""
    scheme = data.get("scheme", "Desconocida").upper()
    card_type = data.get("type", "Desconocido").capitalize()
    brand = data.get("brand", "")

    bank = data.get("bank", {})
    bank_name = bank.get("name", "Desconocido")
    bank_url = bank.get("url", "")
    bank_phone = bank.get("phone", "")

    country = data.get("country", {})
    country_name = country.get("name", "Desconocido")
    country_code = country.get("alpha2", "")
    flag = FLAG_MAP.get(country_code, "🌍")

    prepaid = data.get("prepaid", False)
    prepaid_text = "✅ Sí" if prepaid else "❌ No"

    lines = [
        f"💳 *Consulta BIN: `{bin_number}`*",
        "─────────────────────",
        f"🏦 *Banco emisor:* {bank_name}",
        f"🃏 *Marca:* {scheme}" + (f" ({brand})" if brand and brand != scheme else ""),
        f"📂 *Tipo:* {card_type}",
        f"🌎 *País:* {flag} {country_name}",
        f"💰 *Prepago:* {prepaid_text}",
    ]

    if bank_url:
        lines.append(f"🔗 *Web banco:* {bank_url}")
    if bank_phone:
        lines.append(f"📞 *Teléfono banco:* {bank_phone}")

    return "\n".join(lines)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 *Bienvenido al Bot de Consulta de BIN*\n\n"
        "Envíame los primeros *6 u 8 dígitos* de una tarjeta y te diré:\n"
        "• 🏦 Banco emisor\n"
        "• 🃏 Marca (Visa, Mastercard, etc.)\n"
        "• 📂 Tipo (débito/crédito)\n"
        "• 🌎 País de origen\n\n"
        "Ejemplo: `411111`",
        parse_mode="Markdown",
    )


async def handle_bin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    chat_type = message.chat.type
    raw_text = message.text or ""

    # En grupos: solo responder si mencionan al bot
    if chat_type in ("group", "supergroup"):
        bot_username = context.bot.username
        mention = f"@{bot_username}"
        if mention not in raw_text:
            return
        text = raw_text.replace(mention, "").strip().replace(" ", "")
    else:
        text = raw_text.strip().replace(" ", "")

    # Validar que sea solo dígitos y longitud correcta
    if not text.isdigit() or not (6 <= len(text) <= 8):
        await message.reply_text(
            "⚠️ Usa el formato: `@TuBot 411111` (6 u 8 dígitos)." if chat_type in ("group", "supergroup")
            else "⚠️ Por favor envía solo los primeros *6 u 8 dígitos* de la tarjeta.",
            parse_mode="Markdown",
        )
        return

    await message.reply_text("🔍 Consultando BIN...")

    data = lookup_bin(text)

    if data is None:
        await message.reply_text(
            "❌ No se encontró información para ese BIN. "
            "Verifica que sea correcto o intenta con otro."
        )
        return

    # Enviar respuesta normal
    response_text = format_response(data, text)
    await message.reply_text(response_text, parse_mode="Markdown")

    # Enviar mensaje extra si el BIN está en la lista especial
    if text in BINS_ESPECIALES:
        await message.reply_text(MENSAJE_ESPECIAL)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ *Cómo usar este bot:*\n\n"
        "1. Envía los primeros 6 u 8 dígitos de una tarjeta\n"
        "2. El bot consultará la base de datos pública de BINs\n"
        "3. Recibirás información del banco y tipo de tarjeta\n\n"
        "*Comandos:*\n"
        "/start - Mensaje de bienvenida\n"
        "/help - Esta ayuda",
        parse_mode="Markdown",
    )


def main():
    if not TELEGRAM_TOKEN:
        raise ValueError("❌ La variable de entorno BOT_TOKEN no está configurada.")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_bin))

    print("✅ Bot iniciado. Presiona Ctrl+C para detener.")
    app.run_polling()


if __name__ == "__main__":
    main()
