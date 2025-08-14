import tkinter as tk
from tkinter import scrolledtext
import pyttsx3
import speech_recognition as sr
import threading
import requests
from datetime import datetime
import time

# =============== Configuration ===============
OPENWEATHER_API_KEY = "8ead06a90db1d78659693d1325dc19bc"  # ← Replace with your API key

# =============== Helper Functions ===============
def get_current_time():
    return time.strftime("%H:%M:%S")

def get_location():
    return "your current location (example)"  # You can use geolocation API if needed

def get_weather(city):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()
        if data.get("main"):
            temp = data["main"]["temp"]
            condition = data["weather"][0]["description"].capitalize()
            return f"{condition}, {temp}°C"
        else:
            return "Weather data not found."
    except Exception as e:
        return f"Error fetching weather: {e}"

# =============== TTS Setup ===============
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def speak(text):
    engine.say(text)
    engine.runAndWait()

# =============== Ollama Integration ===============
def query_ollama(prompt, model='deepseek-r1:1.5b'):
    try:
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                'model': model,
                'prompt': prompt,
                'stream': False
            }
        )
        data = response.json()
        return data['response'].strip()
    except Exception as e:
        return f"Error communicating with LLM: {e}"

# =============== FAQ Dictionary ===============
faq = {
    "hi": "Hello there!",
    "hello": "Hi! How can I help?",
    "what is your name": "I'm a JARVIS.",
    "how are you": "I'm good, thanks for asking!",
    "help": (
        "Try asking:\n"
        "- hello / hi\n"
        "- what is your name\n"
        "- how are you\n"
        "- time / date / location\n"
        "- weather in [city]"
    ),
    "quit": "Goodbye!"
}

# =============== Core Bot Logic ===============
def get_bot_response(user_input):
    user_input = user_input.lower().strip()

    # Exact match from FAQ
    if user_input in faq:
        response = faq[user_input]
        return response() if callable(response) else response

    # Keyword-based custom logic
    if "time" in user_input:
        return f"The current time is {get_current_time()}"
    if "date" in user_input:
        return f"Today's date is {datetime.now().strftime('%Y-%m-%d')}"
    if "weather in " in user_input:
        city = user_input.split("weather in")[-1].strip()
        return f"The weather in {city.title()} is {get_weather(city)}"
    if "weather" in user_input:
        return "Please specify the city like 'weather in Paris'."
    if "location" in user_input:
        return f"You're in {get_location()}"

    # Otherwise use LLM
    return query_ollama(user_input)

# =============== GUI Handlers ===============
def send():
    user_input = entry.get()
    if user_input:
        chat_log.insert(tk.END, "You: " + user_input + '\n')
        response = get_bot_response(user_input)
        chat_log.insert(tk.END, "Bot: " + response + '\n\n')
        entry.delete(0, tk.END)
        chat_log.yview(tk.END)
        speak(response)

def listen_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        speak("I'm listening...")
        try:
            audio = recognizer.listen(source, timeout=5)
            user_input = recognizer.recognize_google(audio)
            entry.delete(0, tk.END)
            entry.insert(0, user_input)
            send()
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that.")
        except sr.RequestError:
            speak("Speech service is not available.")
        except sr.WaitTimeoutError:
            speak("No speech detected.")

def voice_thread():
    threading.Thread(target=listen_voice).start()

# =============== GUI Setup ===============
root = tk.Tk()
root.title("Voice-Enabled AI Chatbot")
root.geometry("500x600")
root.configure(bg="#1e1e2e")

chat_log = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 12), bg="#2c2c3c", fg="#f8f8f2")
chat_log.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

entry = tk.Entry(root, font=("Arial", 14), bg="#44475a", fg="#f8f8f2")
entry.pack(padx=10, pady=10, fill=tk.X)

frame = tk.Frame(root, bg="#1e1e2e")
frame.pack(pady=5)

send_button = tk.Button(frame, text="Send", font=("Arial", 12), bg="#6272a4", fg="#ffffff", command=send)
send_button.pack(side=tk.LEFT, padx=10)

voice_button = tk.Button(frame, text="🎤 Voice", font=("Arial", 12), bg="#50fa7b", fg="#000000", command=voice_thread)
voice_button.pack(side=tk.LEFT, padx=10)

# =============== Mainloop ===============
root.mainloop()