import pyttsx3
import speech_recognition as sr
import wikipedia
import webbrowser
import requests
import pywhatkit
import serial
import time

# 🔹 Cloudflare API details
API_TOKEN = "IUbHbOtYIB7IHG9n62Caw9D4qNDLV4cImu276i5x"
ACCOUNT_ID = "637027441353e69707371d147280cd1f"
MODEL_NAME = "@cf/meta/llama-3.1-8b-instruct"
# 🔹 News API key~
NEWS_API_KEY = "04edcf7651e74cadb8df7b8dec139931"

# ✅ Connect to Arduino (change COM port if needed)
arduino = serial.Serial('COM4', 9600)
time.sleep(2)  # Wait for connection to establish

# Initialize text-to-speech engine
engine = pyttsx3.init()
engine.setProperty("rate", 170)

# Conversation memory
conversation_history = []


def speak(text):
    """Converts text to speech."""
    engine.say(text)
    engine.runAndWait()


def take_command():
    """Captures voice command from user."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.pause_threshold = 1
        try:
            audio = recognizer.listen(source)
            query = recognizer.recognize_google(audio, language="en-in")
            print(f"You said: {query}")
            return query.lower()
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that.")
            return ""
        except sr.RequestError:
            speak("Could not connect to the service.")
            return ""


def dispense_drink(drink):
    """Sends signal to Arduino to dispense the drink."""
    drinks = {
        "coke": "COKE",
        "sprite": "SPRITE",
        "fanta": "FANTA"
    }
    
    if drink in drinks:
        speak(f"Dispensing {drink}...")
        arduino.write(drinks[drink].encode())  # Send drink name to Arduino
        time.sleep(2)  # Give time for motor to activate
        speak(f"{drink} is ready. Enjoy!")
    else:
        speak(f"Sorry, {drink} is not available.")


def chat_with_ai(prompt):
    """Gets a short, assistant-like response from Cloudflare Workers AI."""
    conversation_history.append({"role": "user", "content": prompt})
    conversation_history_trimmed = conversation_history[-5:]

    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/{MODEL_NAME}"
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messages": [
            {"role": "system", "content": "You are a virtual assistant like Alexa. Keep responses short and precise."}
        ] + conversation_history_trimmed,
        "max_tokens": 50,
        "temperature": 0.7
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            reply = response.json().get("result", {}).get("response", "").strip()
            if reply:
                conversation_history.append({"role": "assistant", "content": reply})
                return reply
            else:
                return "I didn't get a response from AI."
        else:
            return f"Cloudflare AI API Error: {response.text}"
    except Exception as e:
        return f"Error processing AI response: {e}"


def play_music(song_name):
    """Plays a song directly from YouTube."""
    speak(f"Playing {song_name} on YouTube")
    pywhatkit.playonyt(song_name)



def open_website(site):
    sites = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "github": "https://www.github.com",
        "facebook": "https://www.facebook.com",
        "linkedin": "https://www.linkedin.com",
        "twitter": "https://www.twitter.com",
        "instagram": "https://www.instagram.com",
        "reddit": "https://www.reddit.com",
        "stackoverflow": "https://www.stackoverflow.com",
        "wikipedia": "https://www.wikipedia.org",
        "amazon": "https://www.amazon.com",
        "whatsapp": "https://web.whatsapp.com",
        "gmail": "https://mail.google.com"
    }
    if site in sites:
        webbrowser.open(sites[site])
        speak(f"Opening {site}")
    else:
        speak("Website not found.")


def search_wikipedia(query):
    try:
        result = wikipedia.summary(query, sentences=2)
        speak(result)
    except wikipedia.exceptions.DisambiguationError:
        speak("Too many results, please be more specific.")
    except wikipedia.exceptions.PageError:
        speak("No information found.")


def jarvis():
    """Main function that runs the AI assistant."""
    speak("Hello, I am Jarvis. How can I assist you?")
    while True:
        query = take_command()

        if "play" in query:
            song_name = query.replace("play", "").strip()
            play_music(song_name)
        # elif "news" in query:
        #     get_news()
        elif "open" in query:
            site = query.replace("open ", "").strip()
            open_website(site)
        elif "search" in query:
            search_query = query.replace("search ", "").strip()
            search_wikipedia(search_query)
        elif "chat" in query or "ai" in query or "tell me about" in query:
            ai_response = chat_with_ai(query)
            speak(ai_response)
        elif "dispense" in query:
            drink = query.replace("dispense", "").strip()
            dispense_drink(drink)
            
        elif "exit" in query or "stop" in query:
            speak("Goodbye!")
            break
        else:
            speak("I'm sorry, I didn't understand that.")


if __name__ == "__main__":
    jarvis()
