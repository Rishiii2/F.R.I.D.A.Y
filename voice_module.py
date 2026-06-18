import speech_recognition as sr
import subprocess
import os

def listen_for_command(timeout: int = 5) -> str:
    """Activates the microphone, listens for a command, and returns the transcribed text."""
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Listening...")
            # We use a short timeout so F.R.I.D.A.Y doesn't hang forever
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
        print("Processing speech...")
        text = recognizer.recognize_google(audio)
        return text
    except sr.WaitTimeoutError:
        return "Microphone timed out. No speech detected."
    except sr.UnknownValueError:
        return "Could not understand audio."
    except Exception as e:
        return f"Voice system error: {str(e)}"

def speak_text(text: str, voice: str = "en-US-ChristopherNeural") -> str:
    """Uses Microsoft Edge TTS to speak text out loud with hyper-realistic intonation."""
    try:
        # Edge-tts has a CLI playback tool installed alongside the module
        # Note: We strip newlines/quotes to avoid breaking the shell command
        clean_text = text.replace('\n', ' ').replace('"', "'")
        
        # We run it asynchronously if we don't want to block, but blocking is fine for small phrases
        subprocess.run(["edge-playback", "--voice", voice, "--text", clean_text], check=True)
        return "Successfully spoke the text out loud."
    except Exception as e:
        return f"Speech output error: {str(e)}"
