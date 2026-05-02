import time
import sys
import tkinter as tk

from automation.os_controller import (
    move_cursor, click, right_click, double_click, press_enter, scroll, open_application, type_text,
    close_window, minimize_window, maximize_window, switch_window, search_web, mouse_down, mouse_up, volume_up, volume_down
)
from feedback.audio_visual import feedback
from vision.gesture_tracker import GestureTracker
from speech.voice_command import SpeechRecognizer
from automation.ai_brain import AIBrain

class LisaPCHelper:
    def __init__(self):
        print("Initializing Lisa PC Helper...")
        feedback.speak("Initializing Lisa PC Helper")
        
        self.gesture_tracker = GestureTracker()
        self.speech_recognizer = SpeechRecognizer(wake_word="hey lisa")
        self.ai_brain = AIBrain()
        
        self.is_running = True
        self.awaiting_command = False
        self.command_timeout = 0
        self.last_click_time = 0

        # Build UI completely in the main thread
        self.root = tk.Tk()
        self.root.title("Lisa PC")
        
        # Position the UI in the top right corner
        screen_w = self.root.winfo_screenwidth()
        x_pos = max(0, screen_w - 320)
        self.root.geometry(f"300x150+{x_pos}+50")
        
        # Make the UI float above all other apps
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.9)
        self.root.configure(bg="#2d2d2d")
        
        self.status_var = tk.StringVar(value="Status: Starting up...")
        self.command_var = tk.StringVar(value="Say 'Hey Lisa'")

        title = tk.Label(self.root, text="👩 Lisa PC Helper", font=("Arial", 14, "bold"), bg="#2d2d2d", fg="white")
        title.pack(pady=(10, 5))
        
        status_lbl = tk.Label(self.root, textvariable=self.status_var, font=("Arial", 10), bg="#2d2d2d", fg="#4CAF50")
        status_lbl.pack()
        
        cmd_lbl = tk.Label(self.root, textvariable=self.command_var, font=("Arial", 10, "italic"), bg="#2d2d2d", fg="#FFC107")
        cmd_lbl.pack(pady=10)
        
        hints = tk.Label(self.root, text="Index=Move | Pinch=Click\nMid=DblClick | Ring=RightClick\nPinky=Enter | 2-Fingers=Scroll", font=("Arial", 8), bg="#2d2d2d", fg="gray")
        hints.pack(side="bottom", pady=5)
        
    def update_status(self, text):
        self.root.after(0, lambda: self.status_var.set(f"Status: {text}"))

    def update_command(self, text):
        self.root.after(0, lambda: self.command_var.set(text))
        
    def _on_gesture(self, x, y, gesture):
        """Callback for vision events - Runs in background thread"""
        current_time = time.time()
        
        # Always move cursor for everything except scroll and volume
        if gesture not in ('scroll', 'volume'):
            move_cursor(x, y)
            self.last_scroll_y = None
            self.last_volume_y = None
            
        if gesture == 'scroll':
            if not hasattr(self, 'last_scroll_y') or self.last_scroll_y is None:
                self.last_scroll_y = y
            else:
                delta_y = y - self.last_scroll_y
                if abs(delta_y) > 10:
                    scroll(int(-delta_y * 0.5))
                    self.last_scroll_y = y
                    
        elif gesture == 'volume':
            if not hasattr(self, 'last_volume_y') or self.last_volume_y is None:
                self.last_volume_y = y
            else:
                delta_y = y - self.last_volume_y
                if abs(delta_y) > 20: # Require a bit more movement for volume ticks
                    if delta_y < 0: # moved up (smaller y)
                        volume_up()
                    else: # moved down
                        volume_down()
                    self.last_volume_y = y
                    
        elif gesture == 'click':
            if not getattr(self, 'is_pinching', False):
                self.is_pinching = True
                self.pinch_start_time = current_time
                self.has_dragged = False
                
            if not getattr(self, 'has_dragged', False) and (current_time - self.pinch_start_time > 0.5):
                mouse_down()
                print(f"Drag Started at ({x}, {y})")
                self.has_dragged = True
        else:
            # If we were pinching but now gesture is something else (like 'move' or another pinch)
            if getattr(self, 'is_pinching', False):
                self.is_pinching = False
                if getattr(self, 'has_dragged', False):
                    mouse_up()
                    print(f"Drop at ({x}, {y})")
                else:
                    if current_time - self.last_click_time > 1.0: # 1 second debounce
                        click()
                        print(f"Clicked at ({x}, {y})")
                        self.last_click_time = current_time
                        
            # Handle other gestures
            if gesture == 'double_click':
                if current_time - self.last_click_time > 1.0:
                    double_click()
                    print(f"Double Clicked at ({x}, {y})")
                    self.last_click_time = current_time
            elif gesture == 'right_click':
                if current_time - self.last_click_time > 1.0:
                    right_click()
                    print(f"Right Clicked at ({x}, {y})")
                    self.last_click_time = current_time
            elif gesture == 'enter':
                if current_time - self.last_click_time > 1.0:
                    press_enter()
                    print("Pressed Enter")
                    self.last_click_time = current_time

    def _check_timeout(self):
        """Periodically checks if the listening state timed out"""
        if self.awaiting_command:
            if time.time() > self.command_timeout:
                self.awaiting_command = False
                self.update_status("Idle")
                self.update_command("Say 'Hey Lisa'")
                feedback.speak("Listening cancelled")
        
        if self.is_running:
            self.root.after(1000, self._check_timeout)

    def _on_speech(self, text, is_wake_word, is_dictation=False):
        """Callback for speech events - Runs in background thread"""
        current_time = time.time()
        
        if is_dictation:
            print(f"Dictating: {text}")
            self.update_command(f"Dict: {text}")
            type_text(text + " ")
            # Keep the dictation session alive
            self.command_timeout = current_time + 60
            return
        
        if is_wake_word:
            print("Wake word detected!")
            self.update_status("Listening...")
            self.update_command("Waiting for command")
            feedback.speak("Yes?")
            self.awaiting_command = True
            self.command_timeout = current_time + 10
            return
            
        if self.awaiting_command:
            print(f"Processing command: {text}")
            self.update_command(f"Cmd: {text}")
            cmd_handled = False
            
            # Explicit overrides that bypass the AI brain for speed/safety
            if "start dictation" in text:
                feedback.speak("Dictation mode started. I will type what you say.")
                self.speech_recognizer.set_dictation_mode(True)
                self.update_status("Dictating...")
                self.update_command("Say 'stop dictation' to exit")
                self.command_timeout = current_time + 60
                return # Skip the cmd_handled reset to keep it awaiting
                
            elif "dictation stopped" in text:
                feedback.speak("Dictation mode ended.")
                cmd_handled = True
                
            elif "stop listening" in text or "turn off lisa" in text:
                feedback.speak("Shutting down.")
                cmd_handled = True
                self._quit()
                
            else:
                # Let the AI Brain interpret the command with screen context
                self.update_status("Thinking...")
                reply = self.ai_brain.process_command(text)
                
                if reply:
                    feedback.speak(reply)
                    
                cmd_handled = True
            

            if cmd_handled:
                self.awaiting_command = False
                self.update_status("Idle")
                if self.is_running:
                    self.root.after(3000, lambda: self.update_command("Say 'Hey Lisa'"))

    def _quit(self):
        print("Shutting down...")
        self.is_running = False
        self.update_status("Shutting Down...")
        self.gesture_tracker.stop_tracking()
        self.speech_recognizer.stop_listening()
        self.root.after(1000, self.root.quit)

    def run(self):
        feedback.speak("System ready.")
        self.update_status("Idle")
        
        print("Starting gesture tracker...")
        self.gesture_tracker.start_tracking(self._on_gesture)
        
        print("Starting voice listener...")
        self.speech_recognizer.start_listening(self._on_speech)
        
        print("Lisa PC Helper is running with UI.")
        
        self.root.protocol("WM_DELETE_WINDOW", self._quit)
        self.root.after(1000, self._check_timeout)
        self.root.mainloop()

if __name__ == "__main__":
    app = LisaPCHelper()
    app.run()
