import customtkinter as ctk
import random
import time
import pygame
import threading
from datetime import datetime
# ========== НАСТРОЙКА CUSTOMTKINTER ==========
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ========== ИНИЦИАЛИЗАЦИЯ ЗВУКА ==========
pygame.mixer.init()

# ========== ОЧИСТКА ФАЙЛОВ ==========
with open('пропущенные работники', 'w', encoding='utf-8') as file:
    file.write('')
with open('нарушители', 'w', encoding='utf-8') as file:
    file.write('')

p = 0
names = []
workers = []
workers_codes = []

# ========== ЗАГРУЗКА РАБОТНИКОВ ==========
with open('список работников', 'r', encoding='utf-8') as file:
    inf = file.read().splitlines()
    if not inf:
        count = int(input('Введите кол-во новых работников \n'))
        for i in range(count):
            new_name = input('Введите фамилию нового работника:  ')
            if new_name:
                names.append(new_name)
    else:
        names = [x for x in inf if x != '']
        count = len(names)

# ========== ГЕНЕРАЦИЯ КОДОВ ==========
codes = list(range(100000))
with open('список кодов', 'w', encoding='utf-8') as file:
    for t in range(count):
        if codes:
            code = random.choice(codes)
            codes.remove(code)
            workers_codes.append(code)
            workers.append(names[t] + ' - ' + str(code))
            file.write(str(code) + '\n')

# ========== ЗАГРУЗКА ТЕМПЕРАТУР ==========
ready = []
new_t = []
with open('данные о температуре', 'r', encoding='utf-8') as file:
    all_tempreature = file.read().splitlines()

if not all_tempreature:
    print('Введите температуру работников ')
    new_temps = []
    for i in range(count):
        temp = input(f'{names[i]}: ')
        new_temps.append(temp)
    with open('данные о температуре', 'w', encoding='utf-8') as f:
        for temp in new_temps:
            f.write(temp + '\n')
    all_tempreature = new_temps

elif len(all_tempreature) < count:
    for i in range(len(all_tempreature), count):
        delta = input(f'введите температуру работника {names[i]} ')
        new_t.append(delta)
        all_tempreature.append(delta)
    for t in range(count - len(new_t)):
        if ' - ' not in names[t]:
            ready.append(names[t] + ': температура - ' + all_tempreature[t] + ',')
    for t in range(len(new_t), count):
        if ' - ' not in names[t]:
            ready.append(names[t] + ': температура - ' + new_t[p] + ',')
            p += 1
else:
    for i in range(count):
        if ' - ' not in names[i]:
            ready.append(names[i] + ': температура - ' + all_tempreature[i] + ',')

for i in range(count):
    ready[i] = ready[i] + f' код пропуска - {workers_codes[i]}'

# ===========ДОБАЛЕНИЕ ДАВЛЕНИЕ =========
pressure_data = []  # список давлений
with open('давление', 'r', encoding='utf-8') as file:
    lines = file.read().splitlines()
    for line in lines:
        try:
            pressure_data.append(float(line.strip()))
        except ValueError:
            print(f"💥 неверные данные о давлении: '{line}'")

# Если давлений меньше, чем работников — дополняем
while len(pressure_data) < count:
    new_press = float(input(f'Введите давление для {names[len(pressure_data)]}: '))
    pressure_data.append(new_press)

# ========== СОХРАНЕНИЕ ДАННЫХ ==========
with open('Допуск', 'w', encoding='utf-8') as file:
    for line in ready:
        file.write(line + '\n')

with open('список работников', 'w', encoding='utf-8') as file:
    for name in names:
        file.write(name + '\n')

# ========== ПЕРЕМЕННЫЕ СОСТОЯНИЯ ==========
count_input = 0
robs = []
passed = []
alarm_active = False
alarm_thread = None
alarm_button = None
status_label = None
log_textbox = None
add_log = None


# ========== ФУНКЦИЯ ТРЕВОГИ ==========
def play_alarm_loop():
    """Бесконечное воспроизведение звука тревоги"""
    global alarm_active
    try:
        pygame.mixer.music.load('industrial-alarm.mp3')
    except Exception as e:
        print(f"Не удалось загрузить звук: {e}")
        return

    while alarm_active:
        try:
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy() and alarm_active:
                time.sleep(0.1)
            if alarm_active:
                time.sleep(0.5)
        except Exception as e:
            print(f"Ошибка воспроизведения: {e}")
            break


def start_alarm():
    """Запускает тревогу"""
    global alarm_active, alarm_thread, alarm_button, status_label, add_log

    if not alarm_active:
        alarm_active = True

        alarm_thread = threading.Thread(target=play_alarm_loop, daemon=True)
        alarm_thread.start()

        if alarm_button is not None:
            alarm_button.pack(pady=10)
        else:
            print("ОШИБКА: alarm_button не создан!")

        if status_label is not None:
            status_label.configure(text="🚨🚨🚨 ТРЕВОГА! НАРУШИТЕЛЬ! 🚨🚨🚨", text_color="red")

        if add_log is not None:
            add_log("🚨 ТРЕВОГА АКТИВИРОВАНА! Ожидание отключения...")


def stop_alarm():
    """Останавливает тревогу"""
    global alarm_active, alarm_button, status_label, add_log

    alarm_active = False
    pygame.mixer.music.stop()

    if alarm_button is not None:
        alarm_button.pack_forget()

    if status_label is not None:
        status_label.configure(text="✅ Тревога отключена", text_color="green")

    if add_log is not None:
        add_log("✅ Тревога отключена")


# ========== GUI НА CUSTOMTKINTER ==========
class SecurityApp:
    def __init__(self):
        global alarm_button, status_label, log_textbox, add_log

        # Создаём главное окно
        self.window = ctk.CTk()
        self.window.title("Пропускная система для ЭС")
        self.window.geometry("700x720")
        self.window.resizable(False, False)

        # Заголовок
        self.title_label = ctk.CTkLabel(
            self.window,
            text="🚪 Пропускная система",
            font=("Arial", 24, "bold")
        )
        self.title_label.pack(pady=(20, 10))

        # Подзаголовок
        self.sub_label = ctk.CTkLabel(
            self.window,
            text="Введите код пропуска",
            font=("Arial", 14)
        )
        self.sub_label.pack(pady=(0, 10))

        # Поле ввода кода
        self.entry = ctk.CTkEntry(
            self.window,
            width=300,
            height=40,
            font=("Arial", 16),
            placeholder_text="Введите код..."
        )
        self.entry.pack(pady=10)
        self.entry.bind("<Return>", lambda event: self.on_submit())

        # Кнопка "Пройти"
        self.button = ctk.CTkButton(
            self.window,
            text="✅ Пройти",
            width=200,
            height=40,
            font=("Arial", 14, "bold"),
            command=self.on_submit
        )
        self.button.pack(pady=10)

        # Метка для вывода сообщений (статус)
        status_label = ctk.CTkLabel(
            self.window,
            text="⏳ Ожидание ввода кода...",
            font=("Arial", 14),
            wraplength=400,
            justify="center"
        )
        status_label.pack(pady=(20, 10))

        # ====== КНОПКА ОТКЛЮЧЕНИЯ ТРЕВОГИ (изначально скрыта) ======
        alarm_button = ctk.CTkButton(
            self.window,
            text="🔇 ОТКЛЮЧИТЬ ТРЕВОГУ",
            width=200,
            height=40,
            font=("Arial", 14, "bold"),
            fg_color="#e74c3c",
            hover_color="#c0392b",
            command=stop_alarm
        )
        # НЕ ПАКУЕМ — будет показана только при тревоге

        # Текстовое поле для логов (история)
        log_textbox = ctk.CTkTextbox(
            self.window,
            width=450,
            height=150,
            font=("Arial", 12),
            state="disabled"
        )
        log_textbox.pack(pady=10)

        # ====== ПРИВЯЗКА ФУНКЦИИ ЛОГА ======
        def log_wrapper(message):
            self.add_log(message)

        add_log = log_wrapper

        # Кнопка выхода
        self.exit_button = ctk.CTkButton(
            self.window,
            text="❌ Выйти",
            width=100,
            height=30,
            font=("Arial", 12),
            fg_color="#e74c3c",
            hover_color="#c0392b",
            command=self.on_exit
        )
        self.exit_button.pack(pady=10)

        # Автофокус на поле ввода
        self.entry.focus()

    def add_log(self, message):
        """Добавляет сообщение в лог-текстбокс"""
        log_textbox.configure(state="normal")
        log_textbox.insert(ctk.END, message + "\n")
        log_textbox.see(ctk.END)
        log_textbox.configure(state="disabled")

    def on_submit(self):
        """Обработчик нажатия кнопки 'Пройти'"""
        global count_input, all_tempreature, alarm_active

        user_input = self.entry.get().strip()
        self.entry.delete(0, ctk.END)

        if not user_input.isdigit():
            status_label.configure(text="❌ Ошибка: введите число!", text_color="red")
            self.add_log("❌ Ошибка: введено не число")
            return

        code = int(user_input)

        # Если тревога активна — блокируем любой ввод, кроме отключения
        if alarm_active:
            status_label.configure(
                text="🚨 ТРЕВОГА! Дождитесь отключения!",
                text_color="red"
            )
            self.add_log("⛔ Попытка ввода во время тревоги")
            return

        # ====== ЛОГИКА ПРОВЕРКИ ======

        # 1️⃣ Уже прошёл сегодня
        if code in passed:
            status_label.configure(text="⏳ Вы уже прошли сегодня", text_color="orange")
            self.add_log(f"⏳ Код {code}: уже прошёл")
            return

        # 2️⃣ Код в чёрном списке нарушителей — ТРЕВОГА СРАЗУ
        if code in robs:
            with open('нарушители', 'a', encoding='utf-8') as f:
                f.write(str(code) + '\n')
            self.add_log(f"🚨 ТРЕВОГА! Код {code} в чёрном списке!")
            start_alarm()
            return

        # 3️⃣ Код существует в базе
        if code in workers_codes:

            idx = workers_codes.index(code)
            try:
                temp = float(all_tempreature[idx])
                press = pressure_data[idx]
                if temp < 37 and press < 140.90 and press > 90.60:
                    status_label.configure(
                        text=f"✅ Проходите, {names[idx]}!",
                        text_color="green")

                    passed.append(code)
                    count_input += 1
                    self.add_log(f"✅ {names[idx]} прошёл (температура {temp}°C, давление ({press:.2f})\n время - {datetime.now().time()}")
                    with open('пропущенные работники', 'a', encoding='utf-8') as f:
                        f.write(f'{names[idx]} на рабочем месте.\n')
                elif press >140.90 :
                    status_label.configure(
                        text=f"❌  {names[idx]}, У вас повышенное давление({press:.2f}), вам надо к врачу!",
                        text_color="red")

                    passed.append(code)
                    count_input += 1
                    self.add_log(f"❌ {names[idx]} непрошёл, повышенное давление ({press:.2f})\n время - {datetime.now().time()}")
                elif press <90.60 :
                    status_label.configure(
                        text=f"❌  {names[idx]}, У вас пониженное давление({press:.2f}), вам надо к врачу!",
                        text_color="red")

                    passed.append(code)
                    count_input += 1
                    self.add_log(f"❌ {names[idx]} непрошёл, пониженное давление ({press:.2f})\n время - {datetime.now().time()}")
                else:
                    status_label.configure(
                        text=f"🌡️ {names[idx]}, у вас температура {temp}°C!\nОбратитесь к врачу.",
                        text_color="red"
                    )
                    self.add_log(f"🌡️ {names[idx]}: температура {temp}°C — доступ запрещён")
                    count_input += 1
            except (ValueError, IndexError):
                status_label.configure(text="⚠️ Ошибка в данных о температуре!", text_color="red")
                self.add_log("⚠️ Ошибка: данные о температуре повреждены")
            return

        # 4️⃣ Код не найден — считаем попытки
        # Используем словарь для подсчёта попыток
        if not hasattr(self, 'failed_attempts'):
            self.failed_attempts = {}

        if code not in self.failed_attempts:
            self.failed_attempts[code] = 1
        else:
            self.failed_attempts[code] += 1

        attempts = self.failed_attempts[code]

        if attempts >= 2:
            # Две неудачные попытки с одним кодом — тревога!
            self.add_log(f"🚨 ТРЕВОГА! 🚨")
            robs.append(code)
            with open('нарушители', 'a', encoding='utf-8') as f:
                f.write(str(code) + '\n')
            start_alarm()
            # Очищаем счётчик для этого кода
            del self.failed_attempts[code]
        else:
            status_label.configure(
                text=f"❌ Код {code} не найден.\n"
                     f"Обратитесь к охраннику.",
                text_color="red"
            )
            self.add_log(f"❌ Код {code}: не зарегистрирован ")

        # Проверка, все ли прошли
        if count_input == len(names):
            status_label.configure(
                text="🎉 ВСЕ РАБОТНИКИ НА РАБОЧИХ МЕСТАХ!",
                text_color="green"
            )
            self.button.configure(state="disabled", text="✅ Все прошли")
            self.add_log("🎉 Все работники на рабочих местах!")

        self.entry.focus()

    def on_exit(self):
        """Выход из программы"""
        global alarm_active
        alarm_active = False
        pygame.mixer.music.stop()
        self.window.quit()
        self.window.destroy()

    def run(self):
        """Запуск приложения"""
        self.window.mainloop()


# ========== ЗАПУСК ==========
if __name__ == "__main__":
    app = SecurityApp()
    app.run()