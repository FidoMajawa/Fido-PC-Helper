import os
import google.generativeai as genai
from PIL import ImageGrab
from dotenv import load_dotenv
from automation import os_controller

# Load env variables (API Key)
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

class AIBrain:
    def __init__(self):
        self.system_prompt = """You are Lisa, a highly intelligent and autonomous AI PC assistant (similar to Jarvis).
You are conversing with the user verbally. You will be provided with a screenshot of their current screen to give you context on what they are looking at.
You have access to a suite of tools to control their computer (opening apps, typing, clicking, moving the mouse, etc).
If the user asks you to perform an action, use the appropriate tool(s) to do so, and then reply conversationally to confirm it is done.
If they ask a question about the screen, use the screenshot to answer them.
Be concise, professional, and helpful in your spoken responses. Do not output markdown, as your response will be read aloud by text-to-speech.
"""
        
        self.tools = [
            os_controller.open_application,
            os_controller.type_text,
            os_controller.close_window,
            os_controller.search_web,
            os_controller.minimize_window,
            os_controller.maximize_window,
            os_controller.switch_window,
            os_controller.move_cursor,
            os_controller.click,
            os_controller.double_click,
            os_controller.right_click,
            os_controller.press_enter,
            os_controller.scroll,
            os_controller.volume_up,
            os_controller.volume_down,
            os_controller.mute_volume,
            os_controller.play_pause_media,
            os_controller.next_track,
            os_controller.prev_track,
            os_controller.set_brightness,
            os_controller.get_battery_status,
            os_controller.sleep_pc,
            os_controller.shutdown_pc,
            os_controller.restart_pc
        ]

        if GEMINI_API_KEY:
            self.model = genai.GenerativeModel(
                model_name='gemini-2.5-flash',
                system_instruction=self.system_prompt,
                tools=self.tools
            )
            self.chat = self.model.start_chat(enable_automatic_function_calling=True)

    def process_command(self, text):
        if not GEMINI_API_KEY:
            return "Gemini API key is not configured."
            
        print("[AIBrain] Taking rapid screenshot for visual context...")
        try:
            screenshot = ImageGrab.grab()
            # Compress it slightly so it sends faster
            screenshot.thumbnail((1920, 1080))
        except Exception as e:
            print(f"[AIBrain] Screenshot error: {e}")
            screenshot = None
            
        prompt = f"User Command: {text}"
        
        print(f"[AIBrain] Sending request to Gemini with text: '{text}'...")
        try:
            # If screenshot failed, just send text
            contents = [screenshot, prompt] if screenshot else [prompt]
            
            response = self.chat.send_message(contents)
            response_text = response.text.strip()
            
            print(f"[AIBrain] Lisa's Response: {response_text}")
            return response_text
        except Exception as e:
            print(f"[AIBrain] Error during Gemini API call: {e}")
            return "I'm sorry, I encountered an error connecting to my AI brain."
