import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.utils import get_random_id
from readability import Readability
import re

# --- НАСТРОЙКИ ---
GROUP_TOKEN = 'vk1.a.iXhnKcS3hTuDEx_mglGnAaNmQg154uBBS_7Vg9NByVI4l63RPKyxU7T-AqB0hQ96SyH7ZiVym3Z-gTDTMyNkdlEOvkn8bDgV3S7nxlRdXt8VZGM4WXCWE-lbEoTpFxgy7Rcv116TXoQ_yVV5QW2Zo6d2t5obFGTmDogOelBXrfrnj0suaVjgxWqsbB1VfEFPnzu9uy_9MaGhH8drzVUOSA'
GROUP_ID = '-237638297'

# --- ФУНКЦИЯ АНАЛИЗА ТЕКСТА ---
def analyze_text(text):
    """Подсчитывает слова, предложения и вычисляет сложность текста."""
    if not text or len(text.strip()) < 10:
        return "Текст слишком короткий для анализа. Отправьте хотя бы 10 символов."

    # Подсчет слов (с помощью регулярного выражения для кириллицы и латиницы)
    words = re.findall(r'[а-яА-Яa-zA-Z]+', text)
    word_count = len(words)
    
    # Подсчет предложений (по знакам .!?;)
    sentences = re.split(r'[.!?;]+', text)
    # Убираем пустые строки
    sentences = [s for s in sentences if s.strip()]
    sentence_count = len(sentences)
    
    # Анализ сложности с помощью py-readability-metrics
    try:
        r = Readability(text)
        flesch = r.flesch() # Тест Флеша
        flesch_kincaid = r.flesch_kincaid() # Тест Флеша-Кинкейда
        
        ease_score = flesch.score
        # Интерпретация для русского языка (примерная)
        if ease_score > 80:
            ease_desc = "Очень легко читать (начальная школа)"
        elif ease_score > 65:
            ease_desc = "Легко читать (средняя школа)"
        elif ease_score > 50:
            ease_desc = "Средняя сложность (старшие классы/студенты)"
        else:
            ease_desc = "Сложный текст (научный/специализированный)"

        grade_level = flesch_kincaid.grade_level
    except Exception as e:
        ease_desc = "Не удалось вычислить"
        grade_level = "Не удалось вычислить"
        print(f"Ошибка при анализе сложности: {e}")

    # Формируем ответ
    result_message = f"""
📊 **Результаты анализа:**
— Количество слов: {word_count}
— Количество предложений: {sentence_count}
— Уровень сложности (Flesch Reading Ease): {ease_desc}
— Примерный уровень образования (Flesch-Kincaid): {grade_level}
"""
    return result_message

# --- ЗАПУСК БОТА ---
def main():
    vk_session = vk_api.VkApi(token=GROUP_TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, group_id=GROUP_ID)

    print("Бот запущен и слушает сообщения...")
    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            if event.obj.message['text']:
                user_id = event.obj.message['from_id']
                user_text = event.obj.message['text']
                print(f"Получено сообщение от {user_id}: {user_text}")
                
                # Анализируем текст и готовим ответ
                response = analyze_text(user_text)
                
                # Отправляем ответ пользователю
                vk.messages.send(
                    user_id=user_id,
                    message=response,
                    random_id=get_random_id()
                )

if __name__ == '__main__':
    main()