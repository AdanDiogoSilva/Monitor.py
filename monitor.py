import time
import requests
from io import BytesIO
from telegram import Bot
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ===== CONFIGURAÇÃO =====
BOT_TOKEN = "8175871959:AAHbCjKkYlApO5kvrBz-hQ3Btos_Qisc1Mk"
CHAT_IDS = set()  # Todos os usuários do bot
URL = "https://www.nfe.fazenda.gov.br/portal/disponibilidade.aspx"
CHECK_INTERVAL = 60  # segundos

bot = Bot(token=BOT_TOKEN)
ultimo_status = None

# ===== Função para pegar screenshot da página =====
def pegar_print():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1200,800")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    driver.get(URL)
    time.sleep(3)  # aguarda carregar

    screenshot = driver.get_screenshot_as_png()
    driver.quit()
    return screenshot

# ===== Comando /start =====
async def start(update: "telegram.Update", context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id not in CHAT_IDS:
        CHAT_IDS.add(chat_id)
        await update.message.reply_text("Bem-vindo! Você será notificado sobre mudanças na página NFe.")
        # Envia o print inicial
        screenshot = pegar_print()
        await bot.send_photo(chat_id=chat_id, photo=BytesIO(screenshot), caption="Status inicial da página.")

# ===== Monitor de mudanças =====
def checar_status():
    global ultimo_status
    try:
        response = requests.get(URL, timeout=10)
        if response.status_code == 200:
            html = response.text
            # Pegando algo simples que muda na página, ex: título ou status
            if "Portal Nacional da Nota Fiscal Eletrônica" in html:
                status_atual = html[0:1000]  # simplificação: pega o começo do HTML para comparar
            else:
                status_atual = html[0:1000]
            
            if ultimo_status is None:
                ultimo_status = status_atual
            elif ultimo_status != status_atual:
                ultimo_status = status_atual
                screenshot = pegar_print()
                for chat_id in CHAT_IDS:
                    bot.send_photo(chat_id=chat_id, photo=BytesIO(screenshot), caption="Status alterado na página NFe!")
    except Exception as e:
        print("Erro ao checar status:", e)

# ===== Loop infinito para monitor =====
def loop_monitor():
    while True:
        checar_status()
        time.sleep(CHECK_INTERVAL)

# ===== Bot Handler =====
if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))

    # Rodar o loop do monitor em paralelo
    import threading
    threading.Thread(target=loop_monitor, daemon=True).start()

    print("Bot rodando...")
    app.run_polling()
