import os
import requests
from flask import Flask, request
from google import genai



TELEGRAM_TOKEN  = os.environ.get("TELEGRAM_TOKEN", "")
GEMINI_API_KEY  = os.environ.get("GEMINI_API_KEY", "")

GEMINI_MODEL = "gemini-3.5-flash-lite"

app = Flask(__name__)

@app.route ("/", methods=["GET"])
def home():
    return "Startup Shark Bot is running!", 200
    #tcp/ip
    #udp
    #1xx - информационные
    #100  continue - сервер поучил начала запроса и ждет осталную часть данных 
    #101 - Switch Protocols - Сервер готов сменить протокол
    #200 - OK -- Успешный результат
    #201 - Сreated  запрос выполнен , создан новый ресурс
    #202 - Accepted -- запрос принят в обработку но не зваершен
    #204 - Not Content -- запрос выполнен но тело ответа отсутствует
    #3xx -- Перенаправление 
    #302 - Found -- Временный перенос ресурса
    #4хх - Ошибки клиента
    #400 - Bad Request -- некоректный запрос
    #401 - 
    #404 - Not Found -- запрошенный ресурс не найден
    #408 - Request Timeout -- сервер не дождался полного запроса от клиента за отведенное время
    #429 - Too Many Request --  перевышен лимит запросов за единицу время
    #5xx - Ошиька сервера
    #500 - Internal Server Error -- внутренная ошибка сервера
    #502 - Bad Gateway -- шлюз получил некотектный ответ от вышестоящего сервера
    #503 - Service Unavaillable -- сервис временно недоступен (техработы, перезагрузка сервера) 


class StartupPitch:
        def __init__(self, author, idea, score, verdict, comment):
            self.author = author
            self.idea = idea
            self.score = score
            self.verdict = verdict
            self.comment = comment

        def format_card(self):
            return (
                f"Стартап-питч: {self.author}\n"
                f"Идея: {self.idea}\n\n"
                f"Оценка инвестора: {self.score}/100\n"
                f"Вердикт: {self.verdict}\n"
                f"Разбор от инвестора: {self.comment}"
            )

class StartupArchive:
    def __init__(self):
        self.pitches = []

    def add_pitch(self, pitch):
        self.pitches.append(pitch)

    def clear_archive(self):
        self.pitches = []

    def get_top(self, limit):
        if not self.pitches:
            return []

        sorted_pitches = sorted(
            self.pitches,
            key=lambda pitch: pitch.score,
            reverse=True
        )
        return sorted_pitches[:limit]

    def format_leader(self):
        top_list = self.get_top(5)
        if not top_list:
            return "Пока нет ни одного стартапа, напиши идею!"

        lines = ["Топ стартапов группы:"]
        for place, pitch in enumerate(top_list, start=1):
            lines.append(
                f"{place}. {pitch.author} — {pitch.idea}\n"
                f"Оценка: {pitch.score}/100 | Вердикт: {pitch.verdict}\n"
                f"Комментарий: {pitch.comment}"
            )
        return "\n\n".join(lines)

archive = StartupArchive()

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True)
    if not data or "message" not in data:
        return "ok", 200

    message = data["message"]
    chat_id = message["chat"]["id"]
    user_name = message.get("from", {}).get("first_name", "Стартапер")
    text = message.get("text", "").strip()

    if not text:
        send_telegram_message(chat_id, "Пришли текст с идеей стартапа!")
        return "ok", 200

    if text == "/start":
        welcome = (
            f"Привет, {user_name}!\n"
            "Я Startup Shark Bot — ИИ-инвестор.\n"
            "Напиши любую идею стартапа, и я оценю её от 1 до 100!\n\n"
            "Команды:\n/top — топ лучших стартапов\n"
            "/clear — очистить рейтинг\n/help — помощь"
        )
        send_telegram_message(chat_id, welcome)
    elif text == "/help":
        help_text = (
            "Как пользоваться ботом:\n"
            "1. Отправь сообщение с идеей стартапа.\n"
            "2. Получи оценку и разбор от ИИ-инвестора.\n"
            "3. Нажми /top, чтобы увидеть рейтинг лучших идей."
        )
        send_telegram_message(chat_id, help_text)
    elif text == "/top":
        send_telegram_message(chat_id, archive.format_leader())
    elif text == "/clear":
        archive.clear_archive()
        send_telegram_message(chat_id, "Рейтинг стартапов очищен! Можно начать новый раунд.")
    else:
        score, verdict, comment = ask_gemini(text)
        new_pitch = StartupPitch(user_name, text, score, verdict, comment)
        archive.add_pitch(new_pitch)
        send_telegram_message(chat_id, new_pitch.format_card())

    return "ok", 200


def ask_gemini(idea_text):
    if not GEMINI_API_KEY:
        return 0, "Ошибка настройки", "Не задан GEMINI_API_KEY на сервере"

    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = (
        "Ты — харизматичный венчурный инвестор из Астаны в стиле Shark Tank. "
        "Оцени идею стартапа с легким юмором, но конструктивно. "
        "Ответь строго в формате трех строк:\n"
        "SCORE: целое число от 1 до 100\n"
        "VERDICT: одна фраза: Инвестирую! / Подумаю! / Мимо!\n"
        "COMMENT: 2-3 коротких предложения: что круто, главный риск и совет\n"
        f"Идея стартапа: {idea_text}"
    )

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )
        raw_text = response.text or ""
    except Exception as error:
        return 0, "Ошибка ИИ", f"Не удалось связаться с Gemini: {error}"

    score = 50
    verdict = "Подумаю!"
    comment = raw_text.strip()

    for line in raw_text.strip().splitlines():
        clean_line = line.strip()
        if clean_line.upper().startswith("SCORE:"):
            digits = "".join(ch for ch in clean_line.split(":", 1)[1] if ch.isdigit())
            if digits:
                score = max(1, min(100, int(digits)))
        elif clean_line.upper().startswith("VERDICT:"):
            verdict = clean_line.split(":", 1)[1].strip()
        elif clean_line.upper().startswith("COMMENT:"):
            comment = clean_line.split(":", 1)[1].strip()

    return score, verdict, comment


def send_telegram_message(chat_id, text):
    if not TELEGRAM_TOKEN:
        print("Ошибка настройки: не задан TELEGRAM_TOKEN")
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}

    try:
        response = requests.post(url, json=payload, timeout=10)
        if not response.ok:
            print(f"Ошибка отправки в Telegram: {response.status_code} {response.text}")
    except Exception as error:
        print(f"Ошибка отправки в Telegram: {error}")

@app.route("/health", methods=["GET"])
def health():
    return {
        "telegram_token_configured": bool(TELEGRAM_TOKEN),
        "gemini_key_configured": bool(GEMINI_API_KEY),
    }, 200


@app.route("/telegram/setup", methods=["GET"])
def telegram_setup():
    if not TELEGRAM_TOKEN:
        return {"ok": False, "error": "TELEGRAM_TOKEN is not configured"}, 500

    webhook_url = f"{request.host_url.rstrip('/')}/webhook"
    telegram_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/setWebhook"

    try:
        response = requests.post(
            telegram_url,
            json={"url": webhook_url, "allowed_updates": ["message"]},
            timeout=10,
        )
        result = response.json()
        return {
            "ok": bool(result.get("ok")),
            "webhook_url": webhook_url,
            "telegram_response": result,
        }, response.status_code
    except Exception as error:
        return {"ok": False, "error": str(error)}, 500

if __name__ == "__main__":
      app.run(debug=True, port= 5000)



