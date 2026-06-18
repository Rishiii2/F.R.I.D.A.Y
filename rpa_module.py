import pyautogui
import time

# Failsafe to allow user to abort by moving mouse to corner
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.5 

def move_and_click(x: int, y: int, button: str = "left", clicks: int = 1) -> str:
    """Moves the mouse to coordinates and clicks."""
    try:
        pyautogui.moveTo(x, y, duration=0.5)
        pyautogui.click(button=button, clicks=clicks)
        return f"Successfully clicked {button} at ({x}, {y})"
    except Exception as e:
        return f"RPA Error: {str(e)}"

def type_text(text: str, press_enter: bool = False) -> str:
    """Types text on the keyboard natively."""
    try:
        pyautogui.write(text, interval=0.05)
        if press_enter:
            pyautogui.press('enter')
        return f"Successfully typed text."
    except Exception as e:
        return f"RPA Error: {str(e)}"

def press_hotkey(keys: list) -> str:
    """Presses a combination of keys (e.g. ['ctrl', 'c'])."""
    try:
        pyautogui.hotkey(*keys)
        return f"Successfully pressed {' + '.join(keys)}"
    except Exception as e:
        return f"RPA Error: {str(e)}"

def get_mouse_position() -> str:
    """Returns the current X,Y coordinates of the mouse."""
    x, y = pyautogui.position()
    return f"Mouse is currently at X:{x}, Y:{y}"
