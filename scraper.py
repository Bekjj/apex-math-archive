import requests
from bs4 import BeautifulSoup
import csv
import os
import time

# Ультимативный список ссылок (Респа, Область, Район, Юниорка)
PAGES_TO_SCRAPE = [
    # --- РЕСПУБЛИКА ---
    {"url": "https://matol.kz/olympiads/1152", "stage": "Республика", "year": "2025", "grade": "9"},
    {"url": "https://matol.kz/olympiads/1153", "stage": "Республика", "year": "2025", "grade": "10"},
    {"url": "https://matol.kz/olympiads/1154", "stage": "Республика", "year": "2025", "grade": "11"},
    {"url": "https://matol.kz/olympiads/1057", "stage": "Республика", "year": "2024", "grade": "9"},
    {"url": "https://matol.kz/olympiads/1058", "stage": "Республика", "year": "2024", "grade": "10"},
    {"url": "https://matol.kz/olympiads/1059", "stage": "Республика", "year": "2024", "grade": "11"},
    {"url": "https://matol.kz/olympiads/875",  "stage": "Республика", "year": "2023", "grade": "9"},
    {"url": "https://matol.kz/olympiads/876",  "stage": "Республика", "year": "2023", "grade": "10"},
    {"url": "https://matol.kz/olympiads/877",  "stage": "Республика", "year": "2023", "grade": "11"},
    {"url": "https://matol.kz/olympiads/752",  "stage": "Республика", "year": "2022", "grade": "9"},
    {"url": "https://matol.kz/olympiads/753",  "stage": "Республика", "year": "2022", "grade": "10"},
    {"url": "https://matol.kz/olympiads/754",  "stage": "Республика", "year": "2022", "grade": "11"},

    # --- ОБЛАСТЬ ---
    {"url": "https://matol.kz/olympiads/1214", "stage": "Область", "year": "2026", "grade": "9"},
    {"url": "https://matol.kz/olympiads/1215", "stage": "Область", "year": "2026", "grade": "10"},
    {"url": "https://matol.kz/olympiads/1216", "stage": "Область", "year": "2026", "grade": "11"},
    {"url": "https://matol.kz/olympiads/1125", "stage": "Область", "year": "2025", "grade": "9"},
    {"url": "https://matol.kz/olympiads/1126", "stage": "Область", "year": "2025", "grade": "10"},
    {"url": "https://matol.kz/olympiads/1127", "stage": "Область", "year": "2025", "grade": "11"},
    {"url": "https://matol.kz/olympiads/1017", "stage": "Область", "year": "2024", "grade": "9"},
    {"url": "https://matol.kz/olympiads/1018", "stage": "Область", "year": "2024", "grade": "10"},
    {"url": "https://matol.kz/olympiads/1019", "stage": "Область", "year": "2024", "grade": "11"},

    # --- РАЙОН ---
    {"url": "https://matol.kz/olympiads/1117", "stage": "Район", "year": "2025", "grade": "9"},
    {"url": "https://matol.kz/olympiads/1118", "stage": "Район", "year": "2025", "grade": "10"},
    {"url": "https://matol.kz/olympiads/1119", "stage": "Район", "year": "2025", "grade": "11"},
    {"url": "https://matol.kz/olympiads/996",  "stage": "Район", "year": "2024", "grade": "9"},
    {"url": "https://matol.kz/olympiads/997",  "stage": "Район", "year": "2024", "grade": "10"},
    {"url": "https://matol.kz/olympiads/998",  "stage": "Район", "year": "2024", "grade": "11"},

    # --- ЮНИОРСКАЯ ---
    {"url": "https://matol.kz/olympiads/1082", "stage": "Юниорская", "year": "2024", "grade": "7"},
    {"url": "https://matol.kz/olympiads/1083", "stage": "Юниорская", "year": "2024", "grade": "8"},
    {"url": "https://matol.kz/olympiads/906",  "stage": "Юниорская", "year": "2023", "grade": "7"},
    {"url": "https://matol.kz/olympiads/907",  "stage": "Юниорская", "year": "2023", "grade": "8"},
    {"url": "https://matol.kz/olympiads/781",  "stage": "Юниорская", "year": "2022", "grade": "7"},
    {"url": "https://matol.kz/olympiads/782",  "stage": "Юниорская", "year": "2022", "grade": "8"}
]

def guess_topic_and_tags(text):
    text_lower = text.lower()
    if any(word in text_lower for word in ["треугольник", "окружность", "прямая", "угол", "касательн", "хорд", "площадь"]):
        return "Геометрия", "планиметрия"
    elif any(word in text_lower for word in ["делится", "целы", "прост", "остаток", "натуральн", "p^", "n!"]):
        return "Теория чисел", "делимость простые_числа"
    elif any(word in text_lower for word in ["клетчатая", "доминош", "раскраш", "игра", "игрок", "монет", "фигура", "граф"]):
        return "Комбинаторика", "логика раскраски"
    else:
        return "Алгебра", "уравнения многочлены"

print("🔥 Запуск глобального сбора задач...")

with open("problems.csv", "w", encoding="utf-8", newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["id", "stage", "grade", "year", "topic", "difficulty", "tags", "condition"])
    
    task_id = 1
    for page in PAGES_TO_SCRAPE:
        try:
            res = requests.get(page["url"], timeout=10)
            res.encoding = 'utf-8'
            soup = BeautifulSoup(res.text, 'html.parser')
            tasks = soup.find_all('b', string=lambda t: t and 'Задача' in t)
            
            for idx, b_tag in enumerate(tasks):
                text = b_tag.parent.get_text(separator=" ", strip=True)
                text = text.split("Задача №")[-1].split(".", 1)[-1].split("комментарий")[0].strip()
                if text.endswith(")"): text = text.rsplit("(", 1)[0].strip()
                
                topic, tags = guess_topic_and_tags(text)
                # Сложность: Районка (3-6), Область (8-12), Респа (13-18), Юниорка (4-8)
                base_diff = {"Район": 4, "Область": 9, "Республика": 14, "Юниорская": 5}.get(page["stage"], 10)
                difficulty = base_diff + idx # Последние задачи в туре всегда сложнее
                
                writer.writerow([task_id, page["stage"], page["grade"], page["year"], topic, difficulty, tags, text])
                task_id += 1
            print(f"  [OK] {page['stage']} {page['year']} {page['grade']} кл.")
            time.sleep(0.5) # Пауза, чтобы сайт нас не забанил
        except Exception as e:
            print(f"  [Error] Ошибка на {page['url']}: {e}")

print(f"\n✅ База готова! Собрано задач: {task_id - 1}")