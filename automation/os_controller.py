import pyautogui
import os
import urllib.parse
import subprocess

# Disable fail-safe if desired, but recommend keeping small pause
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.05

def move_cursor(x: int, y: int):
    """Moves the mouse cursor to the specified absolute (x, y) coordinates on the screen."""
    try:
        pyautogui.moveTo(x, y)
        print(f"[OS] Moved cursor to ({x}, {y})")
    except Exception as e:
        print(f"Error moving cursor: {e}")

def click():
    """Performs a left mouse click at the current cursor position."""
    pyautogui.click()
    print("[OS] Left clicked")

def double_click():
    """Performs a double left mouse click at the current cursor position."""
    pyautogui.doubleClick()
    print("[OS] Double clicked")

def mouse_down():
    """Presses and holds the left mouse button down."""
    pyautogui.mouseDown()
    print("[OS] Mouse down")

def mouse_up():
    """Releases the left mouse button."""
    pyautogui.mouseUp()
    print("[OS] Mouse up")

def right_click():
    """Performs a right mouse click at the current cursor position."""
    pyautogui.rightClick()
    print("[OS] Right clicked")

def press_enter():
    """Simulates pressing the Enter key on the keyboard."""
    pyautogui.press('enter')
    print("[OS] Pressed Enter")

def scroll(amount: int):
    """Scrolls the screen vertically. Positive amount scrolls up, negative amount scrolls down."""
    pyautogui.scroll(amount)
    print(f"[OS] Scrolled by {amount}")

def volume_up():
    """Increases the system volume."""
    pyautogui.press('volumeup')
    print("[OS] Volume up")

def volume_down():
    """Decreases the system volume."""
    pyautogui.press('volumedown')
    print("[OS] Volume down")

def mute_volume():
    """Mutes or unmutes the system volume."""
    pyautogui.press('volumemute')
    print("[OS] Toggled mute")

def play_pause_media():
    """Plays or pauses the currently active media."""
    pyautogui.press('playpause')
    print("[OS] Play/Pause media")

def next_track():
    """Skips to the next media track."""
    pyautogui.press('nexttrack')
    print("[OS] Next track")

def prev_track():
    """Goes back to the previous media track."""
    pyautogui.press('prevtrack')
    print("[OS] Previous track")

def set_brightness(level: int):
    """Sets the screen brightness to a specific percentage (0-100)."""
    level = max(0, min(100, level))
    os.system(f'powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})')
    print(f"[OS] Set brightness to {level}%")

def get_battery_status() -> str:
    """Returns the current battery percentage as a string, or an error if not on a laptop."""
    try:
        result = subprocess.run(
            ['powershell', '-Command', '(Get-WmiObject Win32_Battery).EstimatedChargeRemaining'],
            capture_output=True, text=True
        )
        level = result.stdout.strip()
        if level:
            print(f"[OS] Battery at {level}%")
            return f"Battery is at {level}%"
        return "Battery information not available (likely a desktop PC)."
    except Exception as e:
        return f"Could not retrieve battery info: {e}"

def sleep_pc():
    """Puts the computer to sleep."""
    print("[OS] Putting PC to sleep")
    os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0')

def shutdown_pc():
    """Initiates a PC shutdown in 5 seconds."""
    print("[OS] Shutting down PC")
    os.system('shutdown /s /t 5')

def restart_pc():
    """Initiates a PC restart in 5 seconds."""
    print("[OS] Restarting PC")
    os.system('shutdown /r /t 5')

def type_text(text: str):
    """Types out the given text string on the keyboard."""
    pyautogui.write(text, interval=0.01)
    print(f"[OS] Typed text: {text}")

def close_window():
    """Closes the currently active window."""
    pyautogui.hotkey('alt', 'f4')
    print("[OS] Closed window")

def minimize_window():
    """Minimizes the currently active window."""
    pyautogui.hotkey('win', 'down')
    print("[OS] Minimized window")

def maximize_window():
    """Maximizes the currently active window."""
    pyautogui.hotkey('win', 'up')
    print("[OS] Maximized window")

def switch_window():
    """Switches to the previous window (simulates Alt+Tab)."""
    pyautogui.hotkey('alt', 'tab')
    print("[OS] Switched window")

def search_web(query: str):
    """Searches the web for the given query using the default web browser."""
    encoded_query = urllib.parse.quote(query.strip())
    os.system(f'start "" "https://www.google.com/search?q={encoded_query}"')
    print(f"[OS] Searched web for: {query}")

def open_application(app_name: str) -> bool:
    """Attempts to open common applications (e.g. 'chrome', 'notepad', 'calculator', 'settings')."""
    app_name = app_name.lower()
    try:
        if "browser" in app_name or "chrome" in app_name:
            os.system('start chrome')
        elif "notepad" in app_name:
            os.system('start notepad')
        elif "calculator" in app_name or "calc" in app_name:
            os.system('start calc')
        elif "explorer" in app_name or "file" in app_name:
            os.system('start explorer')
        elif "settings" in app_name:
            os.system('start ms-settings:')
        elif "task manager" in app_name:
            os.system('start taskmgr')
        elif "command prompt" in app_name or "terminal" in app_name:
            os.system('start cmd')
        else:
            # Fallback attempt
            os.system(f'start {app_name}')
        print(f"[OS] Opened application: {app_name}")
        return True
    except Exception as e:
        print(f"Failed to open application {app_name}: {e}")
        return False
