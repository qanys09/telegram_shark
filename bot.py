import os
import requests
from flask import Flask, request
from google import genai
import time



TELEGRAM_TOKEN  = os.environ.get("TELEGRAM_TOKEN", "")
GEMINI_API_KEY  = os.environ.get("GEMINI_API_KEY", "")

GEMINI_MODEL = "gemini-3.5-flash-lite"

app = Flask(__name__)

user_modes = {}

def get_role_prompt(mode):
    if mode == "mentor":
        return (
            "Ты - добрый и поддерживающий IT-ментор"
            "Хвали студента за  смелость о решениях, мягко подсказывай улучшения и вдохновляй на запуск"
        )
    elif mode == "pofigist":
        return  (
        "Ты — абсолютно безразличный критик, которому всё надоело. Ничему не удивляйся и не восхищайся. "
        "Критикуй каждую идею с сухим и абсурдным юмором. Отвечай так, будто тебя заставили оценивать стартапы. "
        "Используй сарказм и неожиданно смешные сравнения. Даже гениальные идеи встречай без энтузиазма. "
        "Критикуй идею, а не человека."
        )
    return(
        "Ты - строгий и харизматичный венчурный инвестор из Астаны (в стиле Shark Tank)"
        "Оценивай идею с легким юмором, ищи слабые место в бизнес модели, но давай честный ответ"
    )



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
        def __init__(self, author, idea, score, verdict, comment, mode):
            self.author = author
            self.idea = idea
            self.score = score
            self.verdict = verdict
            self.comment = comment
            self.mode = mode

        def format_card(self):
            
            if self.mode == "shark":
                mode_label = "Режим акулы"
            elif self.mode == "pofigist":
                mode_label = "Режим пофигиста"
            else:
                mode_label = "Режим ментора"


            return (
                f"Стартап-питч: {self.author}\n"
                f"Стиль разбора: {mode_label}\n"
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
        sorted_list = bubble_sort_pitches(self.pitches)
        return sorted_list[:limit]

       
        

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
    
    def format_stats(self):
        total = len(self.pitches)
        if total ==0:
            return "Пока нет данных для статистики. Пришли идею стартапа!"
        score_sum = 0
        best_pitch = self.pitches[0]
        worst_pitch = self.pitches[0]
        invest_count = 0

        for pitch in self.pitches:
            score_sum += pitch.score

            if pitch.score > best_pitch.score:
                best_pitch = pitch 
            if pitch.score < worst_pitch.score:
                worst_pitch = pitch

            if "Инвестирую" in pitch.verdict:
                invest_count += 1
        avg             =  round((score_sum / total), 1)
        invest_percent    =  round((invest_count / total) * 100) 

        return (
            f"Статистика группы:\n\n"
            f"Всего идей: {total}\n"
            f"Получили «Инвестирую!»: {invest_count} ({invest_percent}%)\n"
            f"Средняя оценка: {avg}/100\n"
            f"Лидер : {best_pitch.author} - {best_pitch.score}/100"
            f"\nСамая рискованная: {worst_pitch.author} - {worst_pitch.score}/100"
        )

    def format_user_pitches(self, author_name):
        my_list = []
        for pitch in self.pitches:
            if pitch.author == author_name:
                my_list.append(pitch)

        if not my_list:
            return f"У пользователя {author_name} пока нет идей."

        sorted_my = bubble_sort_pitches(my_list)
        lines =[
                f"Мои стартапы ({author_name})",
                f"Всего идей: {len(sorted_my)}"
             ]
             
        num = 1
        for pitch in sorted_my:
            lines.append(f"{num} {pitch.score}/100 ({pitch.verdict}) - {pitch.idea}")
            num += 1
        return"\n".join(lines)


       
        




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
   




    elif text.lower() in ("/top", "🏆 топ-5", "топ-5"):
        send_telegram_message(chat_id, archive.format_leader())

    elif text.lower() in ("/clear", "🗑️ очистить", "очистить"):
        archive.clear_archive()
        send_telegram_message(chat_id, "Рейтинг стартапов очищен! Можно начать новый раунд.")
    
    elif text.lower() in ("/stats", "stats", "📊 статистика", "статистика"):
        send_telegram_message(chat_id, archive.format_stats())
    

    elif text.lower() in ("/my", "💡 мои идеи", "мои идеи"):
        send_telegram_message(chat_id, archive.format_user_pitches(user_name))

    elif text.lower() in ("/mentor", "🧠 режим ментора", "режим ментора", "ментор"):
        user_modes[chat_id] = "mentor"
        send_telegram_message(chat_id, "Включен режим ментора" )


    elif text.lower() in ("/shark", "🦈 режим акулы", "режим акулы", "акула"):
        user_modes[chat_id] = "shark"
        send_telegram_message(chat_id, "Включен режим акулы")

    elif text.lower() in ("/pofigist", "🗿 режим пофигиста", "режим пофигиста", "пофигист"):
        user_modes[chat_id] = "pofigist"
        send_telegram_message(chat_id, "Включен режим пофигиста")



 
    else:
        current_mode = user_modes.get(chat_id, "shark")
        score, verdict, comment = ask_gemini(text, current_mode)
        new_pitch = StartupPitch(user_name, text, score, verdict, comment, current_mode)
        archive.add_pitch(new_pitch)
        send_telegram_message(chat_id, new_pitch.format_card())

    return "ok", 200

def log_speed(func):
    def wrapper(*args):
        start_time = time.time()
        result = func(*args)
        elapsed = round(time.time() - start_time, 2)
        print (f"{func.__name__} отработала за {elapsed}сек.")
        return result
    return wrapper


# @log_speed
# def demo_func(text):
#     return f"Проверенно: {text}"
@log_speed
def ask_gemini(idea_text, mode="shark"):
    if not GEMINI_API_KEY:
        return 0, "Ошибка настройки", "Не задан GEMINI_API_KEY на сервере"

    client = genai.Client(api_key=GEMINI_API_KEY)
    #TODO доделать интеграцию  модификации (выбора ролей)

    role_text = get_role_prompt(mode)


    
    

    prompt = (
        f"{role_text}\n"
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


def send_telegram_message(chat_id, text, with_menu=True):
    if not TELEGRAM_TOKEN:
        print("Ошибка настройки: не задан TELEGRAM_TOKEN")
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    if with_menu:
        payload["reply_markup"] = {
            "keyboard":
           [ [{"text" : "🏆 Топ-5"}, {"text" : "📊 Статистика"}],
            [{"text" : "💡 Мои идеи"}, {"text" : "🗑️ Очистить"}],
            [{"text" : "🦈 Режим акулы", "style" : "danger"}, {"text" : "🧠 Режим ментора", "style" : "success"}],
            [{"text" : "🗿 Режим пофигиста", "style" : "primary"}]
        ],
    "resize_keyboard":True
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if not response.ok:
            print(f"Ошибка отправки в Telegram: {response.status_code} {response.text}")
    except Exception as error:
        print(f"Ошибка отправки в Telegram: {error}")

def bubble_sort_pitches(items):
    sorted_list = items.copy()
    n = len(sorted_list)
    for i in range(n):
            swapped  = False
            for j in range(0, n - i - 1):
                if sorted_list[j].score < sorted_list[j+1].score:
                    temp = sorted_list[j]
                    sorted_list[j] = sorted_list[j + 1]
                    sorted_list[j + 1 ] = temp
                    swapped = True
            if not swapped:
                break

    return sorted_list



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



