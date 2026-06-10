import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import sqlite3
import os

TOKEN = '8938935723:AAGZl1b7vni7W1LAl1SPjjFaL50abylW4Vg'

bot = telebot.TeleBot(TOKEN)

# Папка для баз данных
if not os.path.exists('databases'):
    os.makedirs('databases')

class FloorManager:
    def __init__(self, floor_name, db_path):
        self.floor_name = floor_name
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('CREATE TABLE IF NOT EXISTS office (id INTEGER PRIMARY KEY, total INTEGER DEFAULT 0)')
        cursor.execute("SELECT * FROM office WHERE id = 1")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO office (id, total) VALUES (1, 0)")
        conn.commit()
        conn.close()
    
    def get_total(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT total FROM office WHERE id = 1")
        total = cursor.fetchone()[0]
        conn.close()
        return total
    
    def add_person(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE office SET total = total + 1 WHERE id = 1")
        conn.commit()
        total = self.get_total()
        conn.close()
        return total
    
    def remove_person(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE office SET total = total - 1 WHERE id = 1")
        conn.commit()
        total = self.get_total()
        conn.close()
        return total

floor_3 = FloorManager("3-й этаж", "databases/floor3.db")
floor_5 = FloorManager("5-й этаж", "databases/floor5.db")
user_current_floor = {}

def main_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(InlineKeyboardButton("🏢 3-й этаж", callback_data="floor_3"))
    keyboard.add(InlineKeyboardButton("🏢 5-й этаж", callback_data="floor_5"))
    return keyboard

def action_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(InlineKeyboardButton("✅ Пришёл в офис", callback_data="action_arrive"))
    keyboard.add(InlineKeyboardButton("❌ Покинул офис", callback_data="action_leave"))
    keyboard.add(InlineKeyboardButton("👥 Узнать число коллег", callback_data="action_count"))
    return keyboard

def after_action_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu"))
    keyboard.add(InlineKeyboardButton("👥 Узнать число коллег", callback_data="action_count"))
    return keyboard

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "👋 Добро пожаловать!\n\nВыберите этаж:", reply_markup=main_keyboard())

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = call.from_user.id
    
    if call.data == "floor_3":
        user_current_floor[user_id] = floor_3
        bot.edit_message_text("📍 3-й этаж\n\nВыберите действие:", call.message.chat.id, call.message.message_id, reply_markup=action_keyboard())
    elif call.data == "floor_5":
        user_current_floor[user_id] = floor_5
        bot.edit_message_text("📍 5-й этаж\n\nВыберите действие:", call.message.chat.id, call.message.message_id, reply_markup=action_keyboard())
    elif call.data == "action_arrive":
        floor = user_current_floor.get(user_id)
        if floor:
            total = floor.add_person()
            bot.edit_message_text(f"✅ Пришёл!\n\n👥 На этаже: {total}", call.message.chat.id, call.message.message_id, reply_markup=after_action_keyboard())
    elif call.data == "action_leave":
        floor = user_current_floor.get(user_id)
        if floor:
            if floor.get_total() > 0:
                total = floor.remove_person()
                bot.edit_message_text(f"❌ Покинул!\n\n👥 На этаже: {total}", call.message.chat.id, call.message.message_id, reply_markup=after_action_keyboard())
            else:
                bot.answer_callback_query(call.id, "❌ Никого нет!", show_alert=True)
    elif call.data == "action_count":
        floor = user_current_floor.get(user_id)
        if floor:
            total = floor.get_total()
            bot.answer_callback_query(call.id, f"👥 На этаже: {total}")
    elif call.data == "main_menu":
        bot.edit_message_text("🏠 Выберите этаж:", call.message.chat.id, call.message.message_id, reply_markup=main_keyboard())

# Запуск бота (polling — работает на Render)
if __name__ == '__main__':
    print("Бот запущен и работает...")
    bot.infinity_polling()
