#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
import subprocess
import datetime
import webbrowser
import threading
import time
import tempfile
from queue import Queue
import pyaudio
from vosk import Model, KaldiRecognizer
from gtts import gTTS

# ========== КОНФИГУРАЦИЯ ==========
MODEL_PATH = os.path.expanduser("~/voice_assistant_model")
WAKE_WORD = "помощник"


def find_terminal():
    """Автоопределение установленного терминала"""
    terminals = ["alacritty"]
    for term in terminals:
        if os.system(f"which {term} > /dev/null 2>&1") == 0:
            return term
    return None


def find_file_manager():
    """Автоопределение файлового менеджера"""
    managers = ["dolphin"]
    for manager in managers:
        if os.system(f"which {manager} > /dev/null 2>&1") == 0:
            return manager
    return None


class VoiceAssistant:
    def __init__(self):

        if not os.path.exists(MODEL_PATH):
            print(f"Ошибка: Модель не найдена в {MODEL_PATH}")
            print("Убедись, что модель распакована в ~/voice_assistant_model/")
            exit(1)

        self.model = Model(MODEL_PATH)
        self.recognizer = KaldiRecognizer(self.model, 16000)

        self.p = pyaudio.PyAudio()
        self.stream = None
        self.command_queue = Queue()
        self.running = True
        self.terminal = find_terminal()
        self.file_manager = find_file_manager()
        self.is_active = False

        print(f" Скажи '{WAKE_WORD}' ")

        if self.terminal:
            print(f" Обнаружен терминал: {self.terminal}")
        else:
            print("Терминал не найден")

        if self.file_manager:
            print(f"Обнаружен файловый менеджер: {self.file_manager}")

    def speak(self, text):
        """Озвучивание текста через gTTS и mpg123"""
        print(f"Ассистент: {text}")

        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
                temp_filename = fp.name

            tts = gTTS(text=text, lang='ru')
            tts.save(temp_filename)

            # Воспроизводим через mpg123 (тихо, без лишних выводов)
            subprocess.run(['mpg123', '-q', temp_filename], check=True, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)

            os.unlink(temp_filename)

        except Exception as e:
            print(f"Ошибка синтеза речи: {e}")
            # Fallback на espeak-ng
            os.system(f'espeak-ng "{text}" 2>/dev/null')

    def listen_continuous(self):
        """Постоянное прослушивание микрофона"""
        try:
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=4000
            )
            self.stream.start_stream()
        except Exception as e:
            print(f"Ошибка открытия микрофона: {e}")
            self.running = False
            return

        print("Слушаю")

        while self.running:
            try:
                data = self.stream.read(4000, exception_on_overflow=False)
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "").lower()

                    if text:
                        print(f"Распознано: {text}")
                        self.command_queue.put(text)
            except Exception as e:
                if self.running:
                    print(f"Ошибка аудио: {e}")
                time.sleep(0.1)

    def execute_command(self, command):
        """Выполнение команд"""
        if WAKE_WORD in command:
            self.is_active = True
            self.speak("Да, слушаю")
            return

        if not self.is_active:
            return

        if "привет" in command:
            self.speak("Приветствую! Добро пожаловать в CachyOS!")
            self.is_active = False

        elif "время" in command:
            now = datetime.datetime.now().strftime("%H часов %M минут")
            self.speak(f"Сейчас {now}")
            self.is_active = False

        elif "дата" in command:
            today = datetime.datetime.now().strftime("%d %B %Y года")
            months = {
                'January': 'января', 'February': 'февраля', 'March': 'марта',
                'April': 'апреля', 'May': 'мая', 'June': 'июня',
                'July': 'июля', 'August': 'августа', 'September': 'сентября',
                'October': 'октября', 'November': 'ноября', 'December': 'декабря'
            }
            for eng, rus in months.items():
                if eng in today:
                    today = today.replace(eng, rus)
                    break
            self.speak(f"Сегодня {today}")
            self.is_active = False

        elif "открой браузер" in command:
            self.speak("Открываю браузер")
            webbrowser.open("https://google.com")
            self.is_active = False

        elif "сталкер" in command:
            self.speak("Открываю")
            webbrowser.open("https://audiokniga.one/stalker/page/8/")
            self.is_active = False

        elif "видео" in command:
            self.speak("Открываю")
            webbrowser.open("https://www.twitch.tv/dedark__")
            self.is_active = False

        elif "аниме" in command:
            self.speak("Открываю")
            webbrowser.open("https://vkvideo.ru/@niumselen")
            self.is_active = False

        elif "открой терминал" in command:
            if self.terminal:
                self.speak("Открываю терминал")
                subprocess.Popen([self.terminal])
            else:
                self.speak("Терминал не найден")
            self.is_active = False

        elif "открой файловый менеджер" in command or "открой папку" in command:
            if self.file_manager:
                self.speak("Открываю файловый менеджер")
                subprocess.Popen([self.file_manager])
            else:
                self.speak("Файловый менеджер не найден")
            self.is_active = False

        elif "обнови систему" in command or "обновить систему" in command:
            self.speak("Обновляю систему")
            if self.terminal:
                subprocess.Popen([self.terminal, "-e", "sudo", "pacman", "-Syu"])
            self.is_active = False

        elif "выключи компьютер" in command:
            self.speak("Выключаю компьютер через 30 секунд")
            os.system("shutdown")
            self.is_active = False

        elif "перезагрузи" in command:
            self.speak("Перезагружаю компьютер")
            os.system("shutdown -r now")
            self.is_active = False

        elif "что ты умеешь" in command:
            self.speak(
                "Я умею: говорить время и дату, открывать браузер, терминал и файловый менеджер, обновлять систему, выключать и перезагружать компьютер")
            self.is_active = False

        elif "пока" in command or "до свидания" in command:
            self.speak("До свидания!")
            self.running = False
            return

        else:
            self.is_active = False

    def process_commands(self):
        """Обработка очереди команд"""
        while self.running:
            if not self.command_queue.empty():
                command = self.command_queue.get()
                self.execute_command(command)
            time.sleep(0.05)

    def run(self):
        """Запуск ассистента"""
        listen_thread = threading.Thread(target=self.listen_continuous, daemon=True)
        listen_thread.start()
        self.process_commands()

    def cleanup(self):
        """Очистка ресурсов"""
        self.running = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.p.terminate()


if __name__ == "__main__":
    # Проверка наличия mpg123
    if os.system("which mpg123 > /dev/null 2>&1") != 0:
        print("mpg123 не установлен. Установи его: sudo pacman -S mpg123")
        print("Или голос может не работать")

    assistant = VoiceAssistant()
    try:
        assistant.run()
    except KeyboardInterrupt:
        print("\n👋 Завершение работы...")
        assistant.cleanup()