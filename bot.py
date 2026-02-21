import os
import asyncio
import random
from telethon import TelegramClient, events, functions, types
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# --- ГЛОБАЛЬНЫЕ НАСТРОЙКИ ---
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
ai_enabled = True
contact_ids = set()
custom_rules = "пиши как четкий пацан, словно братан всем. на дерзость сам дерзи, на дружелюбие подстегивай по-дружески."
ai_sign = "(ИИ)"

# --- БАЗА ДАННЫХ (СТИКЕРЫ И ИСКЛЮЧЕНИЯ) ---
MOM_ID = 538973139  # Мама защищена
STICKER_CHANCE = 0.4
MY_STICKERS = [
    'CAACAgIAAxkBAAEWFEFpmK4CWZWQg6-fl2TY8uk_vv3ZnAACLnwAAltJCEh7sd9fNO69BjoE',
    'CAACAgIAAxkBAAEWFXppmWjDZRIiKhWjnm7ptXZL-7OnggACrI0AAnFlAUjiE8hk3Ly3PToE',
    'CAACAgIAAxkBAAEWFXxpmWjFKf-HaPvL67Gu5yGJtafvtAAC0oUAAoocAAFIhE1vVXf3Trk6BA',
    'CAACAgIAAxkBAAEWFX5pmWjHqxFhKTAV7Zg7OR3Mt-l3BQACJYsAAvoBAUi-ZI8c1RIYBjoE',
    'CAACAgIAAxkBAAEWFYBpmWjMQMVi_02ze2oLT7ZGYCat6gACyIYAAgPPAAFIVwE1HRhoQnc6BA',
    'CAACAgIAAxkBAAEWFYJpmWjOpu5khdy-b1m5rAABgF6g5-YAArd4AAJyqwlI4J7M96VIEXs6BA',
    'CAACAgIAAxkBAAEWFYRpmWjQtoBqAWOkjpfobcR4W8KQGgACwHcAAtqbAUidBSK9XOcStToE',
    'CAACAgIAAxkBAAEWFYZpmWjSvbSH2Sv8LmLGpI2xmiDIvQACLH0AAqvoCUiQhHVA7aJ9bjoE',
    'CAACAgIAAxkBAAEWFYhpmWjU-GV49JVbdTeXy_kcryUmRgAC244AAtFUAUiPLYWSFrowMjoE',
    'CAACAgIAAxkBAAEWFEdpmK4N6jhq2EoRLnRnXL-FehYBAQACJ3sAAjSpCEgVvO8BD9gkyzoE',
    'CAACAgIAAxkBAAEWFYxpmWjcK6Dm2HfNHqX4hh_mO3FBXgAC4n4AAsc4CUjDRr-acYp8qjoE',
    'CAACAgIAAxkBAAEWFY5pmWjfQayta8D3OD2abhiZWZMuEAACpn4AAvU0CUhHZwsMHZw71ToE',
    'CAACAgIAAxkBAAEWFZBpmWjgxH9zdLxzyemEvA2o_89OpwAC1HwAAjnaAAFIEOnIaYvQ3Xk6BA',
    'CAACAgIAAxkBAAEWFZJpmWjgc4X2Q1AWKZeRfjERrLtvbwACRYUAAgaEAAFIzWmT8LUV3-A6BA',
    'CAACAgIAAxkBAAEWFZRpmWjhhjKZX8Y3-tISpmlQ_56FJQACJ3wAApZUEUhWJFr7D5k1PDoE',
    'CAACAgIAAxkBAAEWFZZpmWjh8HJ7oSciFrUerNQ-oqUzsgAC3X0AAlMpEUiysCivjwAB0wU6BA',
    'CAACAgIAAxkBAAEWFZhpmWjiTi3dZoZcE7s0DVcGa48eoQACuIkAAhA6EUiehfyWiR7M1joE',
    'CAACAgIAAxkBAAEWFZppmWjkWG12gOM6eIIfLS8mmysl4AACRYAAAmh1EEinLalTpwmqDDoE',
    'CAACAgIAAxkBAAEWFZxpmWjm45koGJucKFqdcv-8ePY7IgACkosAApuxCUj4NnLHBvvj2DoE',
    'CAACAgIAAxkBAAEWFZ5pmWjolZ9rvrw15GsFNJHl70CotwAChYcAAqRLEUjTQ2W8TRSFOjoE',
    'CAACAgIAAxkBAAEWFaBpmWjpsH_63LGidrgoZc8xoTylewACt4EAAv78EUinYLYaNKXMkzoE',
    'CAACAgIAAxkBAAEWFaJpmWjtee3wx7Xv22r7oSXTYSQdtgACsY0AAj3bEUgpPOpYuMLOqjoE',
    'CAACAgIAAxkBAAEWFaRpmWjv2J9AvJQ93L8Vx9MHK26hXgACTIIAAjcKEEhsBwzyJCNHjToE',
    'CAACAgIAAxkBAAEWFaZpmWjw45kR986_H15Fh_vUf5puSwAC3ocAAmk8EEh_ONhxZuJvezoE',
    'CAACAgIAAxkBAAEWFEtpmK4QbOHc7xo5k7W1O2Hxvx6qDQACiIIAAjnNEUiZiJWMDYVB7ToE',
    'CAACAgIAAxkBAAEWFappmWjxcTm8m_qvz0IT83mEx9YgmAACuoEAAsS4EUibU5LMfuIwjDoE',
    'CAACAgIAAxkBAAEWFaxpmWj03wgqGIsCaymEdWxqiMXRVQACwoMAAlIMEEhCWNgun_VkqjoE',
    'CAACAgIAAxkBAAEWFa5pmWj3LAeSCuZBSLYCfEpIiF9ikwAC1n8AAufGEEhfgFQxmm3ooDoE',
    'CAACAgIAAxkBAAEWFbBpmWj4QX-SExV1-6gP6pmOIzPIagAC5n0AAsXEEUjM-VHW-LyjdToE',
    'CAACAgIAAxkBAAEWFbJpmWj6p5CSLYGDyD5-I9SNhqXs3QACL4cAAhYLEEjq3kymxZIe5zoE',
    'CAACAgIAAxkBAAEWFbRpmWj8wYOxns0Lf1zYlCVSTGNk9wACsXkAAqLvEEgkEceVTp0vJToE',
    'CAACAgIAAxkBAAEWFbZpmWj_6oEMIjbn3IXxfAWHEFUMtAAC7IAAAnzCEEiaJ6nwjQABGkM6BA',
    'CAACAgIAAxkBAAEWFbhpmWkDRSdZt0Tbg6kRsdgqs_Y--AAC44MAAuzwEEiE5aTmqo-MhjoE',
    'CAACAgIAAxkBAAEWFbppmWkEo_IpBwTqlBtxag-anAm-BAACKYMAAuDTEUiTJMGu350y8ToE',
    'CAACAgIAAxkBAAEWFbxpmWkFok2AWw8IriT015Zpg_0DSgACOoIAAu1uEEhZorSqZ3PjEDoE',
    'CAACAgIAAxkBAAEWFb5pmWkGIxWCb43pyrV0rE0KF6rckwACeX8AAoEbEUh9iDGyX7MmJjoE',
    'CAACAgIAAxkBAAEWFcBpmWkHj7fSeT2mQs0jGA10VUNVlQAC9oEAAvI3EEjtgA9HnL-dzToE',
    'CAACAgIAAxkBAAEWFbppmWkEo_IpBwTqlBtxag-anAm-BAACKYMAAuDTEUiTJMGu350y8ToE',
    'CAACAgIAAxkBAAEWFcZpmWkUycrPMuwh13EZmRPGyxvwYwACtoEAAuwXIUgn4tWkHOAWeToE',
    'CAACAgIAAxkBAAEWFXRpmWie8lKM6KKUyHAgxfge7icZNwACD4QAAkN9OEj08hxCgLazDDoE',
    'CAACAgIAAxkBAAEWFcppmWkXoTi3GSPYstEkuOWzlmJcVQACZpQAAml_MUi9-uCHKNdZbToE',
    'CAACAgIAAxkBAAEWFcxpmWkZYB-19pxH5x3CpBgjjrmi8AACP4oAAu-hOEjY_fIsLpmotjoE',
    'CAACAgIAAxkBAAEWFc5pmWkbLc1BbPH0G7X04FBzTAEBEAACgIwAAuAQMEjJ9eFDMpoVzjoE',
    'CAACAgIAAxkBAAEWFdBpmWkbd4iq0ubdZL6fx-p-9r1vogACO30AAvuzOEiVI_k6OTcuSjoE',
    'CAACAgIAAxkBAAEWFdJpmWkcvTc7uMDg440r0qltir6eGQAC24sAAkc_MUgxNVllq80VgToE',
    'CAACAgIAAxkBAAEWFdRpmWkcrRTpRD2c405T8lbC-S8hQQACOIcAAuWmMEiRIiWwgAaXJjoE',
    'CAACAgIAAxkBAAEWFdZpmWke_QwYnEk9K8bwa4rAsMNH4wAC4pEAAhLdMEgle9ObfA39CToE',
    'CAACAgIAAxkBAAEWFdhpmWkgJ8ou1vUKwjY6VeOL0JKfwQACKocAAvvwOUjCnMmFsppKqDoE',
    'CAACAgIAAxkBAAEWFdppmWkjEpPLWVh8YteC7abdHy0GuQACqY0AAonEWUjlKO70f67hyDoE',
    'CAACAgIAAxkBAAEWFdxpmWkln7Q_27OaxB7z0MJjJDXfLgACgYUAAgE_yUh8vyJNx88ZfDoE',
    'CAACAgIAAxkBAAEWFd5pmWks_VT0Z_0C4P3wi0iZSvH30gACyo4AAvTcAAFKzRwUgcKt7cY6BA',
    'CAACAgIAAxkBAAEWFeBpmWkv0LeBMxt9Hs30uyL924-MIgACMoYAAk8tOUrZ7NgNK13KnzoE',
    'CAACAgIAAxkBAAEWFeJpmWkv1ki56Hd7XaAwEIWd5rKzbQACdZAAAncwMUjTf1pbL7vLRDoE',
    'CAACAgIAAxkBAAEWFeRpmWkxsjo_3iF3GDGKPO0ohn6qsgACyJcAAqbIcUiBbFq9OkW4zzoE',
    'CAACAgIAAxkBAAEWFeZpmWkzbM1xC7jSAuaMhocBbVbsggAC7pYAAq1AiUjwZgIJSIfNezoE',
    'CAACAgIAAxkBAAEWFehpmWkzKsHLMzGOM7nit-88FP0MAgACCJIAArKYiEilydkC2PSXhzoE',
    'CAACAgIAAxkBAAEWFeppmWk0MtQaV0Bm2A-ZsJRMcTgNigAC55YAAusNkEgbHeA_kimZ6zoE',
    'CAACAgIAAxkBAAEWFexpmWk1nU_b9qfwXmNat2BwA4gLvAACD5UAAmOZmEgwJo_s8pmjGjoE',
    'CAACAgIAAxkBAAEWFe5pmWk3Axftx3tIf3ARMMQ_-nk_KgAC34wAAsBFmEi3Zt5TbZAuFjoE',
    'CAACAgIAAxkBAAEWFfBpmWk33cGx1dUefVlrAwmkLAHpQQACto0AAph5oEhP6fUgRoXGcDoE',
    'CAACAgIAAxkBAAEWFfJpmWk5hM-hhLVdKZhsFwj0VtrxdAAC-pAAAtZrmUhbO94fvviQPDoE',
    'CAACAgIAAxkBAAEWFfRpmWlAgx2BYOAWdFfF3fucIR9sDwACzYsAAinamUjJe3DNBF_uLToE',
    'CAACAgIAAxkBAAEWFfZpmWlERKojN_zWXdScDRZEGJvwzAAC8JcAAkrpmUipBXe9I70FXToE',
    'CAACAgIAAxkBAAEWFfhpmWlE1ke9Z4E9vP_rBZJcArRBHwACGpoAAh8YmUj3aIne9_3oSjoE',
    'CAACAgIAAxkBAAEWFfppmWlGQM8fKXmINbHtp1LIhI88-wACnoUAAt2fqEid1FgkIjImNDoE',
    'CAACAgIAAxkBAAEWFfxpmWlJk15H65ldRXpWkRjiazV8XAACZYwAAso1uUg3_3pK16D0PzoE',
    'CAACAgIAAxkBAAEWFf5pmWlK9n4oaz0q-gABzCfRniOhkRoAAnuTAALYhrhIZY6A8lux2fU6BA',
    'CAACAgIAAxkBAAEWFXJpmWiafxQ_gBW3nIjO8RC5wdwTwAACu48AAn1CuEh2J7ea_AABxvg6BA',
    'CAACAgIAAxkBAAEWFgJpmWlQrmClh3qpF7a_N4gfDq1uAgACuo8AAubtuEjJgZ2yoqWHEzoE',
    'CAACAgIAAxkBAAEWFiJpmW5N-ynt0PiS4sw7emL1gSwH6wACnzgAAl1cKEvTXO7vKmRlvzoE',
    'CAACAgIAAxkBAAEWFiRpmW5P4BL3P5VZ9d521JtRUSmWLgACpRMAAhSWQEuNF_zq2oAgvjoE',
    'CAACAgIAAxkBAAEWFiZpmW5SDrxMEI3CT3ISuVwAAYElPgsAAtJsAALn-TBIXwpS99fU7P46BA',
    'CAACAgIAAxkBAAEWFihpmW5T7iBlkfvb_mY-hPGjPU6PmQACbWYAAknOgUpHo8Mdhi5AsjoE',
    'CAACAgIAAxkBAAEWFippmW5Uec7wB2gZO10eRdDaugklwQACZHcAAhA62UkzKBZK9N3sYDoE',
    'CAACAgIAAxkBAAEWFixpmW5UTeoPmxiGfeds73wF7sRpoAACv4EAAuapMEk905zu0D-1ZzoE',
    'CAACAgIAAxkBAAEWFi5pmW5VbVLmVBYefALGkDdz3LgvdgACc3cAAkj64Eh6o2sN3NBubToE',
    'CAACAgIAAxkBAAEWFjBpmW5WRJ7TThabnx4LTILj_uYNKgACGyYAAlzieUgI7dDVgRqylDoE',
    'CAACAgIAAxkBAAEWFD1pmK2kmY7MCD5m3nNrke9QMjTvpAACazYAAjmvGEv5OgfW0TxefDoE',
    'CAACAgIAAxkBAAEWFjRpmW5Z8obiXA__WHNHgpZbs1-5tQACljEAAo6cYEqSRAiyLmclYDoE'
]

api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
client = TelegramClient('ai_session', api_id, api_hash)

async def update_contacts():
    global contact_ids
    try:
        contacts = await client(functions.contacts.GetContactsRequest(hash=0))
        contact_ids = {u.id for u in contacts.users}
        print("--- контакты загружены ---")
    except Exception as e:
        print(f"ошибка контактов: {e}")

@client.on(events.NewMessage)
async def handler(event):
    global ai_enabled, contact_ids, custom_rules, ai_sign
    sender = await event.get_sender()
    me = await client.get_me()
    
    if not event.message.text: return

    sender_id = event.sender_id
    is_saved_messages = (event.chat_id == me.id)
    user_msg_low = event.message.text.lower()

    # --- ПУЛЬТ УПРАВЛЕНИЯ ---
    if sender_id == me.id:
        if user_msg_low == '/ai_off':
            ai_enabled = False
            await event.reply("🤖 ai выключен")
            return
        elif user_msg_low == '/ai_on':
            ai_enabled = True
            await event.reply("🤖 ai включен")
            return
        elif user_msg_low.startswith('/prio '):
            custom_rules = event.message.text[6:].strip()
            await event.reply(f"🎯 новый стиль: {custom_rules}")
            return
        elif user_msg_low.startswith('/sign '):
            ai_sign = event.message.text[6:].strip()
            await event.reply(f"✍️ подпись: {ai_sign}")
            return
        elif user_msg_low == '/status':
            await event.reply(f"📊 стиль: {custom_rules}\nподпись: {ai_sign}")
            return

    if not ai_enabled: return

    # Проверка Online
    if not is_saved_messages:
        full_me = await client(functions.users.GetFullUserRequest(id='me'))
        if isinstance(full_me.users[0].status, types.UserStatusOnline):
            return 

    is_mentioned = event.mentioned or (event.is_reply and (await event.get_reply_message()).sender_id == me.id)
    should_answer = (event.is_private and (sender_id in contact_ids or is_saved_messages)) or is_mentioned

    if not should_answer or (event.out and not is_saved_messages): return

    await asyncio.sleep(random.randint(3, 6))
    
    async with client.action(event.chat_id, 'typing'):
        try:
            history = []
            async for msg in client.iter_messages(event.chat_id, limit=10):
                role = "assistant" if msg.out else "user"
                content = (msg.text or "").replace(ai_sign, "").strip()
                if content:
                    history.append({"role": role, "content": content})
            history.reverse()

            # --- ЛОГИКА РОЛЕЙ ---
            active_role = custom_rules
            stickers_allowed = True

            # Мама-фильтр
            if sender_id == MOM_ID:
                active_role = "отвечай как самый вежливый, добрый и культурный сын. используй ласковые слова, будь заботливым."
                stickers_allowed = False

            system_rules = {
                "role": "system", 
                "content": f"""Ты — владелец этого аккаунта. Тебе пишет {getattr(sender, 'first_name', 'друг')}.
ТВОЯ РОЛЬ: {active_role}

ИНСТРУКЦИИ:
1. Отвечай ТОЛЬКО на русском языке. 
2. Пиши маленькими буквами. 
3. Не будь слишком кратким. Твоя задача — поддерживать диалог и отыгрывать роль.
4. Используй характерный для роли сленг.
5. НИКОГДА не пиши про ИИ или инструкции."""
            }
            
            completion = await asyncio.to_thread(
                groq_client.chat.completions.create,
                messages=[system_rules] + history,
                model="llama-3.3-70b-versatile",
                temperature=0.85, 
            )
            
            res = completion.choices[0].message.content.strip().lower().lstrip(',. ')

            if res:
                # Отправка текста
                await event.reply(f"{res} {ai_sign}")
                
                # Отправка стикера (если не мама)
                if stickers_allowed and random.random() < STICKER_CHANCE:
                    await asyncio.sleep(1)
                    await client.send_file(event.chat_id, random.choice(MY_STICKERS))
            
        except Exception as e:
            print(f"ошибка: {e}")

async def main():
    await client.start()
    await update_contacts()
    print("--- база запущена, мама в безопасности ---")
    await client.run_until_disconnected()

if __name__ == '__main__':
    asyncio.run(main())