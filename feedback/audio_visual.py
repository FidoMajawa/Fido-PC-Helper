import pyttsx3
import threading
import queue

class FeedbackSystem:
    def __init__(self):
        self.q = queue.Queue()
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()
        
    def _worker(self):
        # init pyttsx3 in the dedicated worker thread to avoid COM/threading issues on Windows
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 170)
            while True:
                text = self.q.get()
                if text is None:
                    break
                try:
                    engine.say(text)
                    engine.runAndWait()
                except Exception as e:
                    print(f"TTS Error inside loop: {e}")
                self.q.task_done()
        except Exception as e:
            print(f"Failed to initialize TTS engine: {e}")
            
    def speak(self, text):
        """Queues text to be spoken asynchronously."""
        print(f"[Feedback] {text}")
        self.q.put(text)

# Global singleton-like instance
feedback = FeedbackSystem()
