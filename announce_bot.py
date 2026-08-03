# ==========================================
# AnnounceBot v3.0
# ЧАСТЬ 1 — ПОДКЛЮЧЕНИЕ
# ==========================================

import telebot
from telebot import types
from google import genai

# ==========================================
# НАСТРОЙКИ
# ==========================================

TELEGRAM_TOKEN = "8944792494:AAED8sX7MekABvCTeKxyjT3ScJQ4RYk8Q2I"

GEMINI_API_KEY = "AQ.Ab8RN6LjNRVl7TBwdEBYIlI8tXimIUXqkVkJNtPZDuygeHAKwA"

GROUP_ID = -5147941734

MODEL_NAME = "gemini-3.6-flash"

# ==========================================
# ПОДКЛЮЧЕНИЕ
# ==========================================

bot = telebot.TeleBot(TELEGRAM_TOKEN)

client = genai.Client(
    api_key=GEMINI_API_KEY
)

# ==========================================
# ПАМЯТЬ
# ==========================================

last_ads = {}

editing_users = {}

print("🤖 AnnounceBot v3.0 загружается...")# ==========================================
# ЧАСТЬ 2 — GEMINI + ГЛАВНОЕ МЕНЮ
# ==========================================

def improve_text(text):

    prompt = f"""
Ты профессиональный редактор объявлений.

Сделай объявление красивым и удобным для чтения.

Правила:
- Исправь ошибки.
- Сделай текст более грамотным.
- Добавь подходящие эмодзи.
- Раздели текст на абзацы.
- Не придумывай информацию.
- Не делай текст слишком длинным.
- Верни только готовое объявление.

Текст:

{text}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


# ==========================================
# ГЛАВНОЕ МЕНЮ
# ==========================================

def main_menu():

    keyboard = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )

    keyboard.row(
        types.KeyboardButton("📝 Создать объявление")
    )

    keyboard.row(
        types.KeyboardButton("ℹ️ О боте"),
        types.KeyboardButton("📋 Помощь")
    )

    return keyboard


# ==========================================
# /START
# ==========================================

@bot.message_handler(commands=["start"])
def start(message):

    bot.send_message(
        message.chat.id,
        "👋 Добро пожаловать в AnnounceBot!\n\n"
        "Этот бот улучшает объявления с помощью Gemini AI.",
        reply_markup=main_menu()
    )# ==========================================
# ЧАСТЬ 3 — О БОТЕ, ПОМОЩЬ, СОЗДАНИЕ ОБЪЯВЛЕНИЯ
# ==========================================

@bot.message_handler(func=lambda m: m.text == "ℹ️ О боте")
def about(message):

    bot.send_message(
        message.chat.id,
        "🤖 AnnounceBot v3.0\n\n"
        "✨ Улучшает объявления с помощью Gemini AI.\n"
        "📢 Позволяет отправить готовое объявление прямо в группу."
    )


@bot.message_handler(commands=["help"])
@bot.message_handler(func=lambda m: m.text == "📋 Помощь")
def help_command(message):

    bot.send_message(
        message.chat.id,
        "📋 Команды:\n\n"
        "/start — открыть меню\n"
        "/help — помощь\n"
        "/status — статус бота\n\n"
        "📝 Создать объявление — начать создание объявления."
    )


# ==========================================
# СОЗДАНИЕ ОБЪЯВЛЕНИЯ
# ==========================================

@bot.message_handler(func=lambda m: m.text == "📝 Создать объявление")
def create_announcement(message):

    msg = bot.send_message(
        message.chat.id,
        "📝 Отправьте текст объявления.\n\n"
        "Gemini улучшит его автоматически."
    )

    bot.register_next_step_handler(
        msg,
        get_announcement
    )# ==========================================
# ЧАСТЬ 4 — ОБРАБОТКА GEMINI + ПРЕДПРОСМОТР
# ==========================================

def get_announcement(message):

    if not message.text:
        bot.send_message(
            message.chat.id,
            "❌ Вы не отправили текст."
        )
        return

    wait = bot.send_message(
        message.chat.id,
        "🤖 Gemini улучшает объявление..."
    )

    try:

        result = improve_text(message.text)

        last_ads[message.chat.id] = result

        keyboard = types.InlineKeyboardMarkup()

        keyboard.row(
            types.InlineKeyboardButton(
                "✅ Отправить",
                callback_data="send"
            ),
            types.InlineKeyboardButton(
                "✏️ Изменить",
                callback_data="edit"
            )
        )

        keyboard.row(
            types.InlineKeyboardButton(
                "❌ Удалить",
                callback_data="delete"
            )
        )

        bot.delete_message(
            message.chat.id,
            wait.message_id
        )

        bot.send_message(
            message.chat.id,
            "✨ <b>Предпросмотр объявления</b>\n\n"
            + result,
            parse_mode="HTML",
            reply_markup=keyboard
        )

    except Exception as e:

        bot.send_message(
            message.chat.id,
            "❌ Ошибка Gemini:\n\n"
            + str(e)
        )# ==========================================
# ЧАСТЬ 5 — КНОПКИ
# ==========================================

@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):

    chat_id = call.message.chat.id

    # ------------------------
    # ОТПРАВИТЬ
    # ------------------------

    if call.data == "send":

        if chat_id not in last_ads:

            bot.answer_callback_query(
                call.id,
                "❌ Объявление не найдено."
            )
            return

        try:

            bot.send_message(
                GROUP_ID,
                last_ads[chat_id]
            )

            bot.answer_callback_query(
                call.id,
                "✅ Отправлено!"
            )

            bot.edit_message_reply_markup(
                chat_id,
                call.message.message_id,
                reply_markup=None
            )

            bot.send_message(
                chat_id,
                "✅ Объявление успешно отправлено в группу!"
            )

            del last_ads[chat_id]

        except Exception as e:

            bot.send_message(
                chat_id,
                "❌ Ошибка отправки:\n\n"
                + str(e)
            )

    # ------------------------
    # УДАЛИТЬ
    # ------------------------

    elif call.data == "delete":

        last_ads.pop(chat_id, None)

        bot.edit_message_text(
            "❌ Объявление удалено.",
            chat_id,
            call.message.message_id
        )

    # ------------------------
    # ИЗМЕНИТЬ
    # ------------------------

    elif call.data == "edit":

        editing_users[chat_id] = True

        bot.answer_callback_query(call.id)

        msg = bot.send_message(
            chat_id,
            "✏️ Отправьте новый текст объявления."
        )

        bot.register_next_step_handler(
            msg,
            get_announcement
        )# ==========================================
# ЧАСТЬ 6 — СТАТУС И ЗАПУСК
# ==========================================

@bot.message_handler(commands=["status"])
def status(message):

    bot.send_message(
        message.chat.id,
        "🤖 AnnounceBot v3.0\n\n"
        "✅ Бот работает\n"
        "✅ Gemini подключен\n"
        "✅ Отправка объявлений работает"
    )


print("""
=========================================
🤖 AnnounceBot v3.0
🚀 Запуск...
=========================================
""")

try:
    bot.infinity_polling(
        skip_pending=True
    )
except Exception as e:
    print("Ошибка запуска:", e)