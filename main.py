import speech_recognition as sr
import webbrowser
import pyttsx3
import time
import musicLibrary
from openai import OpenAI
from gtts import gTTS
import pygame
import os

recognizer = sr.Recognizer()
recognizer.energy_threshold = 4000
recognizer.dynamic_energy_threshold = True

def speak_old(text):
    """Create fresh engine for each speech"""
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        del engine
    except Exception as e:
        print(f"Speech error: {e}")

def speak(text):
    """
    Plays TTS as audio via pygame. Avoids using fake .mp4 for gTTS.
    Clean, single loop, no multiple responses.
    """
    tts_file = "robo.mp3"
    try:
        # Generate audio only
        tts = gTTS(text)
        tts.save(tts_file)

        # Initialize pygame audio
        pygame.mixer.init()
        pygame.mixer.music.load(tts_file)
        pygame.mixer.music.play()

        # Optional simple window for visuals
        pygame.init()
        screen = pygame.display.set_mode((400, 200))
        pygame.display.set_caption("Robo Speaking")
        clock = pygame.time.Clock()

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.mixer.music.stop()

            # End loop when audio finishes
            if not pygame.mixer.music.get_busy():
                running = False

            screen.fill((0, 0, 0))  # blank visual
            pygame.display.update()
            clock.tick(30)

        pygame.quit()

    finally:
        if os.path.exists(tts_file):
            os.remove(tts_file)

def aiProcess(command):
    client = OpenAI(api_key="")
    
    completion = client.chat.completions.create(
        model="gpt-4o-mini",  
        messages=[
            {"role": "system", "content": "You are a virtual assistant named robo skilled in general tasks like Alexa and Google Cloud. Give short response please"},
            {"role": "user", "content": command}
        ]
    )
    return completion.choices[0].message.content


def processCommand(c):
    print(f"Processing command: {c}")
    c = c.lower().strip()
    
    # Exit command 
    if "stop listening" in c or "exit" in c or "bye" in c:
        speak("Goodbye")
        return False  # Listening close
        
    elif "open google" in c or "google" in c:
        speak("Opening Google")
        webbrowser.open("https://google.com")
        return True  # added
        
    elif "open facebook" in c or "facebook" in c:
        speak("Opening Facebook")
        webbrowser.open("https://facebook.com")
        return True 
        
    elif "open instagram" in c or "instagram" in c:
        speak("Opening Instagram")
        webbrowser.open("https://instagram.com")
        return True 
        
    elif "open x" in c or "twitter" in c:
        speak("Opening X")
        webbrowser.open("https://x.com")
        return True 
        
    elif "open github" in c or "github" in c:
        speak("Opening Github")
        webbrowser.open("https://github.com")
        return True 
        
    elif "open linkedin" in c or "linkedin" in c:
        speak("Opening LinkedIn")
        webbrowser.open("https://linkedin.com")
        return True 
        
    elif "open youtube" in c or "youtube" in c:
        speak("Opening Youtube")
        webbrowser.open("https://youtube.com")
        return True 
        
    elif c.startswith("play"):
        try:
            song = c.split(" ")[1] 
            link = musicLibrary.music[song]
            webbrowser.open(link)
            speak(f"Playing {song}")
            return True 
        except:
            speak("Song not found")
            return True 
        
    # Let OpenAI handle the request
    else:
        try:
            output = aiProcess(c)
            speak(output)
            return True  
        except Exception as e:
            print(f"AI Error: {e}")
            speak("Sorry, I had trouble processing that")
            return True 


if __name__ == "__main__":
    speak("Initializing robo...")
    print("Robo is ready!")
    
    active_mode = False  # Track active mode
    
    while True:
        try:
            if not active_mode:
                # Wake word listen
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    print("Listening for wake word 'robo'...")
                    audio = recognizer.listen(source, timeout=3, phrase_time_limit=2)
                
                word = recognizer.recognize_google(audio)
                print(f"Heard: {word}")
                
                if "robo" in word.lower():
                    print("Wake word detected! Entering active mode...")
                    speak("Yes, I'm listening.")
                    active_mode = True
                    time.sleep(1)
            
            else:
                # Active mode - direct command
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    print("Robo Active... Speak your command (or say 'exit')")
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
                command = recognizer.recognize_google(audio)
                print(f"Command received: {command}")
                
                # Command process
                continue_listening = processCommand(command)
                
                if continue_listening == False:  # শুধু False হলেই বন্ধ হবে
                    active_mode = False
                    print("Exiting active mode...")
                
                time.sleep(0.5)
        
        except sr.WaitTimeoutError:
            if active_mode:
                print("No command heard, still listening...")
            pass
        except sr.UnknownValueError:
            if active_mode:
                print("Could not understand, please repeat")
                speak("Sorry, please repeat")
        except sr.RequestError as e:
            print(f"Could not request results; {e}")
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(1)