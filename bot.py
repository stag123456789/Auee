import telebot
import random
import sqlite3

# ===== ТВОИ ДАННЫЕ (УЖЕ ВСТАВЛЕНЫ) =====
TOKEN = "8548854212:AAE3zcxLljzV6sxA4XnsiAeJS3HS2M0ORuw"
ADMIN_ID = 8302346583
# =======================================

DROP_CHANCE = 0.15

bot = telebot.TeleBot(TOKEN)

# База данных
conn = sqlite3.connect('gifts.db', check_same_thread=False)
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS gifts (link TEXT, used INTEGER DEFAULT 0)')
c.execute('CREATE TABLE IF NOT EXISTS stats (msgs INTEGER DEFAULT 0, given INTEGER DEFAULT 0)')
c.execute('INSERT OR IGNORE INTO stats (msgs, given) VALUES (0, 0)')
conn.commit()

def add_gift(link):
    c.execute('INSERT INTO gifts (link) VALUES (?)', (link,))
    conn.commit()
    c.execute('SELECT COUNT(*) FROM gifts WHERE used=0')
    return c.fetchone()[0]

def get_gift():
    c.execute('SELECT link FROM gifts WHERE used=0 ORDER BY RANDOM() LIMIT 1')
    link = c.fetchone()
    if link:
        c.execute('UPDATE gifts SET used=1 WHERE link=?', (link[0],))
        conn.commit()
        return link[0]
    return None

def available():
    c.execute('SELECT COUNT(*) FROM gifts WHERE used=0')
    return c.fetchone()[0]

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID)
def admin(m):
    if m.text.startswith('http'):
        cnt = add_gift(m.text)
        bot.reply_to(m, f'✅ Добавлено. В банке: {cnt}')
    elif m.text == '/stats':
        c.execute('SELECT msgs, given FROM stats')
        msgs, given = c.fetchone()
        bot.reply_to(m, f'📊 Сообщений: {msgs}\n🎁 Выдано: {given}\n💰 В банке: {available()}')

@bot.message_handler(func=lambda m: m.chat.type == 'private' and m.from_user.id != ADMIN_ID)
def user(m):
    c.execute('UPDATE stats SET msgs = msgs + 1')
    conn.commit()
    
    if random.random() > DROP_CHANCE:
        return
    
    if available() == 0:
        bot.send_message(m.chat.id, '😕 Банк пуст, подарков нет!')
        bot.send_message(ADMIN_ID, '⚠️ Банк пуст! Добавь ссылки.')
        return
    
    gift = get_gift()
    if gift:
        c.execute('UPDATE stats SET given = given + 1')
        conn.commit()
        bot.send_message(m.chat.id, f'🎁 Поздравляю!\n{gift}')

print('Бот запущен!')
bot.infinity_polling()
