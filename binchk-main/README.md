# 💳 Bot de Consulta de BIN para Telegram

Bot que consulta información de BINs de tarjetas usando la API pública de binlist.net.

## ¿Qué muestra?
- 🏦 Banco emisor
- 🃏 Marca (Visa, Mastercard, etc.)
- 📂 Tipo (débito/crédito)
- 🌎 País de origen
- 💰 Si es prepago

## Configuración

1. Abre `bin_bot.py` y reemplaza `TU_TOKEN_AQUI` con tu token de BotFather
2. Instala dependencias: `pip install -r requirements.txt`
3. Ejecuta: `python bin_bot.py`

## Uso en Telegram

**En grupo:**
```
@TuBot 411111
```

**En privado:**
```
411111
```

## Deploy en Render

1. Sube esta carpeta a GitHub
2. En Render: New → Background Worker
3. Conecta el repositorio
4. Start Command: `python bin_bot.py`
5. Plan: Free → Deploy
