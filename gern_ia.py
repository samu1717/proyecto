from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ConversationHandler, ContextTypes, filters)
from telegram import Update
import openai, base64, os, random, requests
from datetime import date

# Variables de entorno
openai.api_key = os.getenv("OPENAI_API_KEY")
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Estados de la conversación
MAD, HNL = range(2)

# Función para generar imagen (igual que antes)
def generar_imagen(mad, hnl):
    colores = ["#FF5733", "#33FF57", "#3357FF", "#FF33A1", "#33FFF6","#EBFF33"]
    tipografias = ["sans-serif", "serif", "display", "handwriting", "modern"]
    color_fondo = random.choice(colores)
    color_texto = random.choice([c for c in colores if c != color_fondo])
    tipografia = random.choice(tipografias)

    prompt = f"""
    Diseña un cartel cuadrado 1024x1024 moderno y profesional
    para redes sociales con el título 'TIPO DE CAMBIO HOY'.
    Incluye claramente los siguientes valores:
    - {mad} junto a la bandera de Marruecos 🇲🇦
    - {hnl} junto a la bandera de Honduras 🇭🇳
    Agrega también la información de contacto:
    - Teléfono: 631 645 115 con un icono de teléfono
    - Ubicación: Viladecans con un icono de ubicación
    Usa colores llamativos: fondo {color_fondo}, texto {color_texto}, 
    tipografía {tipografia}. Varía la distribución de los elementos y
    agrega detalles decorativos modernos (sombras, degradados, formas geométricas,Monedas,Billetes..)
    para que cada día el cartel sea único y atractivo para redes sociales.
"""

    try:
        response = openai.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size="1024x1024"
        )
        image_base64 = response.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)

        file_name = f"cambio_{date.today()}.png"
        with open(file_name, "wb") as f:
            f.write(image_bytes)

        return file_name
    except Exception as e:
        print("Error generando imagen:", e)
        return None

# Función para enviar imagen
def enviar_imagen(chat_id, file_name, mensaje="Aquí está tu cartel ✅"):
    url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"
    with open(file_name, "rb") as f:
        files = {"photo": f}
        data = {"chat_id": chat_id, "caption": mensaje}
        requests.post(url, data=data, files=files)

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Hola! Ingresa el cambio de Marruecos:")
    return MAD

# Recibir MAD
async def recibir_mad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['mad'] = update.message.text
    await update.message.reply_text("Ahora ingresa el cambio de Honduras:")
    return HNL

# Recibir HNL y generar cartel
async def recibir_hnl(update: Update, context: ContextTypes.DEFAULT_TYPE):
    hnl = update.message.text
    mad = context.user_data['mad']
    await update.message.reply_text("🖌 Generando tu cartel, espera unos segundos...")

    file_name = generar_imagen(mad, hnl)
    if file_name:
        enviar_imagen(update.message.chat_id, file_name)
    else:
        await update.message.reply_text("❌ No se pudo generar la imagen.")

    return ConversationHandler.END

# Cancelar
async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Conversación cancelada.")
    return ConversationHandler.END

# MAIN
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            MAD: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_mad)],
            HNL: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_hnl)],
        },
        fallbacks=[CommandHandler("cancel", cancelar)]
    )

    app.add_handler(conv_handler)

    print("Bot iniciado...")
    app.run_polling()

if __name__ == "__main__":
    main()




