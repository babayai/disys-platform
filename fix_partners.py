import os
import re

# --- НАСТРОЙКИ ---
LANDING_DIR = "/home/alsogg/DISYS/landing"
IMG_DIR = os.path.join(LANDING_DIR, "img")
HTML_FILE = os.path.join(LANDING_DIR, "index.html")

# --- 1. СКАЧИВАНИЕ ЛОГОТИПОВ (ИСПРАВЛЕНИЕ БИТЫХ) ---
print("⬇️ Скачиваем правильные логотипы...")
logos = {
    "partner1.svg": "https://cdn.worldvectorlogo.com/logos/meta-1.svg",       # Meta
    "partner2.svg": "https://cdn.worldvectorlogo.com/logos/google-1-1.svg",   # Google
    "partner3.svg": "https://cdn.worldvectorlogo.com/logos/telegram-1.svg",   # Telegram
    "partner4.svg": "https://raw.githubusercontent.com/langusto/amocrm-api/master/assets/logo.svg", # AmoCRM
    "partner5.svg": "https://sipuni.com/images/logo_sipuni_blue.svg",         # Sipuni
    "partner6.svg": "https://sensei.bz/assets/images/logo.svg",               # Sensei
    "partner7.svg": "https://upload.wikimedia.org/wikipedia/commons/c/c3/Python-logo-notext.svg", # Python
    "partner8.svg": "https://cdn.worldvectorlogo.com/logos/yandex-2.svg"      # Yandex
}

for filename, url in logos.items():
    # Используем curl с User-Agent, чтобы обойти блокировки
    os.system(f'curl -s -L -A "Mozilla/5.0" -o {os.path.join(IMG_DIR, filename)} "{url}"')

print("✅ Логотипы обновлены.")

# --- 2. ПОДГОТОВКА НОВОГО HTML (СЕТКА) ---
# Мы делаем картинки крупнее (h-16 = 64px) и ставим их в сетку
new_html_block = """
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <div class="grid grid-cols-2 md:grid-cols-4 gap-12 items-center justify-items-center">
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-10 md:h-12 w-auto object-contain" src="img/partner1.svg" alt="Meta">
                    </div>
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-8 md:h-10 w-auto object-contain" src="img/partner2.svg" alt="Google">
                    </div>
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-12 md:h-14 w-auto object-contain" src="img/partner3.svg" alt="Telegram">
                    </div>
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-8 md:h-10 w-auto object-contain" src="img/partner4.svg" alt="AmoCRM">
                    </div>
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-8 md:h-10 w-auto object-contain" src="img/partner5.svg" alt="Sipuni">
                    </div>
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-8 md:h-10 w-auto object-contain" src="img/partner6.svg" alt="Sensei">
                    </div>
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-12 md:h-14 w-auto object-contain" src="img/partner7.svg" alt="Python">
                    </div>
                    <div class="grayscale hover:grayscale-0 transition duration-300 opacity-80 hover:opacity-100">
                        <img class="h-10 md:h-12 w-auto object-contain" src="img/partner8.svg" alt="Yandex">
                    </div>
                </div>
            </div>
            """

# --- 3. ЗАМЕНА В ФАЙЛЕ ---
print("🔧 Начинаем операцию замены кода...")

# Бэкап
os.system(f"cp {HTML_FILE} {HTML_FILE}.bak")
print("💾 Бэкап создан: index.html.bak")

with open(HTML_FILE, 'r') as f:
    content = f.read()

# Ищем старый блок (marquee) с помощью регулярных выражений
# Мы ищем div с классом animate-marquee и закрывающий его div
pattern = r'<div class="animate-marquee[^>]*>.*?</div>'
match = re.search(pattern, content, re.DOTALL)

if match:
    # Заменяем найденный кусок на новый
    new_content = content.replace(match.group(0), new_html_block)
    
    # Также уберем градиентные шторки, если они есть рядом (они мешают сетке)
    new_content = re.sub(r'<div class="absolute[^>]*bg-gradient-to-l[^>]*></div>', '', new_content)
    new_content = re.sub(r'<div class="absolute[^>]*bg-gradient-to-r[^>]*></div>', '', new_content)

    with open(HTML_FILE, 'w') as f:
        f.write(new_content)
    print("✅ УСПЕХ! Бегущая строка заменена на Сетку (Grid).")
else:
    print("⚠️ ОШИБКА: Не удалось найти блок animate-marquee автоматически.")
    print("Возможно, код уже изменен.")
