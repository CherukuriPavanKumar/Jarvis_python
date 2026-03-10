import pyttsx3
import speech_recognition as sr
import wikipedia
import webbrowser
import requests
import pywhatkit


# 🔹 Cloudflare API details
API_TOKEN = "IUbHbOtYIB7IHG9n62Caw9D4qNDLV4cImu276i5x"
ACCOUNT_ID = "637027441353e69707371d147280cd1f"
MODEL_NAME = "@cf/meta/llama-3.1-8b-instruct"
# 🔹 News API key
NEWS_API_KEY = "04edcf7651e74cadb8df7b8dec139931"


# Initialize text-to-speech engine
engine = pyttsx3.init()
engine.setProperty("rate", 170)
print("Initializing Jarvis...")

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



def chat_with_ai(prompt):
    """Gets a short, assistant-like response from Cloudflare Workers AI."""

    conversation_history.append({"role": "user", "content": prompt})  # Store user query
    conversation_history_trimmed = conversation_history[-5:]  # Keep recent history

    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/{MODEL_NAME}"
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messages": [
            {"role": "system", "content": "You are a virtual assistant like Alexa. Keep responses short and precise."}
        ] + conversation_history_trimmed,
        "max_tokens": 50,  # Limits response length
        "temperature": 0.7  # Controls randomness (0 = more factual, 1 = more creative)
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        print("Cloudflare AI API Response:", response.text)  # ✅ Debugging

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

def get_news():
    urls = [
        f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}",
        f"https://newsapi.org/v2/top-headlines?country=us&apiKey={NEWS_API_KEY}",
        f"https://newsapi.org/v2/everything?q=india&sortBy=publishedAt&apiKey={NEWS_API_KEY}"
    ]

    for url in urls:
        try:
            response = requests.get(url)
            data = response.json()
            articles = data.get("articles", [])[:5]

            if articles:
                speak("Here are the top news headlines:")
                for i, article in enumerate(articles):
                    title = article.get("title", "No title")
                    speak(f"News {i+1}: {title}")
                return
        except Exception as e:
            print("Error fetching news:", e)

    speak("Sorry, I couldn't find any news at the moment.")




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
        elif "news" in query:
            get_news()
        elif "open" in query:
            site = query.replace("open ", "").strip()
            open_website(site) 
        elif "search" in query:
            search_query = query.replace("search ", "").strip()
            search_wikipedia(search_query)
        elif "chat" in query or "ai" in query or "tell me about" in query:
            ai_response = chat_with_ai(query)
            speak(ai_response)
        elif "exit" in query or "stop" in query:
            speak("Goodbye!")
            break
        else:
                speak("I'm sorry, I didn't understand that.")

if __name__ == "__main__":
    jarvis()
