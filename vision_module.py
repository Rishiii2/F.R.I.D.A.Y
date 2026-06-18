import pyautogui
import ollama
import os
import base64
from io import BytesIO

def take_screenshot(filename="current_screen.png") -> str:
    """Takes a screenshot and saves it locally."""
    screenshot = pyautogui.screenshot()
    filepath = os.path.join(os.getcwd(), filename)
    screenshot.save(filepath)
    return filepath

def analyze_screen(prompt: str = "Describe what is on the screen in detail.") -> str:
    """Takes a screenshot and uses LLaVA to answer a question about the screen."""
    try:
        filepath = take_screenshot()
        with open(filepath, "rb") as image_file:
            image_data = image_file.read()

        response = ollama.chat(
            model='llava',
            messages=[{
                'role': 'user',
                'content': prompt,
                'images': [image_data]
            }]
        )
        return response['message']['content']
    except Exception as e:
        return f"Vision system error: {str(e)}"
