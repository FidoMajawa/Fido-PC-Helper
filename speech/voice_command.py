import os
import sys
import queue
import time
import sounddevice as sd
import vosk
import json
import threading
import speech_recognition as sr

class SpeechRecognizer:
    def __init__(self, wake_word="lisa"):
        self.wake_word = wake_word.lower()
        self.q = queue.Queue()
        self.model = None
        self.is_listening = False
        
        self.awaiting_command = False
        self.command_audio_buffer = bytearray()
        self.ignore_until = 0.0
        
        # Disable Vosk verbose logging
        vosk.SetLogLevel(-1)

        print("Loading Vosk Offline Model... If first run, this might take a moment to download ~40MB.")
        try:
            self.model = vosk.Model(lang="en-us")
            print("Vosk Model Loaded Successfully.")
        except Exception as e:
            print(f"Failed to load Vosk model. Error: {e}")
            
    def _audio_callback(self, indata, frames, time_info, status):
        """Triggered for each audio block."""
        if status:
            print(status, file=sys.stderr)
        self.q.put(bytes(indata))
        
    def start_listening(self, callback):
        """
        Starts listening to the microphone in a loop.
        callback(text, is_wake_word_detected)
        """
        if self.model is None:
            callback("Error: Speech model not loaded", False)
            return

        self.is_listening = True
        
        def _listen_loop():
            # Get default sample rate from sounddevice
            try:
                device_info = sd.query_devices(sd.default.device[0], 'input')
                samplerate = int(device_info['default_samplerate'])
            except Exception as e:
                print(f"Error getting default audio device: {e}")
                samplerate = 16000 # fallback
            
            recognizer = vosk.KaldiRecognizer(self.model, samplerate)
            google_recognizer = sr.Recognizer()
            
            try:
                with sd.RawInputStream(samplerate=samplerate, blocksize=8000, device=None, dtype='int16',
                                       channels=1, callback=self._audio_callback):
                    print("Microphone listening asynchronously...")
                    
                    while self.is_listening:
                        data = self.q.get()
                        
                        if self.awaiting_command and time.time() > self.ignore_until:
                            self.command_audio_buffer.extend(data)
                            
                        if recognizer.AcceptWaveform(data):
                            result = recognizer.Result()
                            res_dict = json.loads(result)
                            text = res_dict.get("text", "").strip()
                            
                            if text:
                                if self.awaiting_command:
                                    print("Silence detected. Processing audio online...")
                                    # If not in dictation, we stop awaiting. If in dictation, we keep awaiting.
                                    if not getattr(self, 'in_dictation_mode', False):
                                        self.awaiting_command = False
                                    
                                    if len(self.command_audio_buffer) > 0:
                                        audio_data = sr.AudioData(bytes(self.command_audio_buffer), samplerate, 2)
                                        self.command_audio_buffer = bytearray()
                                        
                                        try:
                                            google_text = google_recognizer.recognize_google(audio_data).lower()
                                            print(f"Google Heard: '{google_text}'")
                                            
                                            if getattr(self, 'in_dictation_mode', False):
                                                if "stop dictation" in google_text:
                                                    self.in_dictation_mode = False
                                                    self.awaiting_command = False
                                                    callback("Dictation stopped", False, is_dictation=False)
                                                else:
                                                    callback(google_text, False, is_dictation=True)
                                            else:
                                                callback(google_text, False, is_dictation=False)
                                        except sr.UnknownValueError:
                                            print("Google could not understand audio")
                                        except sr.RequestError as e:
                                            print(f"Google SR request error: {e}")
                                            # Fallback to vosk
                                            callback(text.lower(), False, is_dictation=getattr(self, 'in_dictation_mode', False))
                                else:
                                    print(f"Vosk Heard: '{text}'")
                                    is_wake = self.wake_word in text.lower()
                                    if is_wake:
                                        self.awaiting_command = True
                                        self.command_audio_buffer = bytearray()
                                        # Ignore the first 0.8 seconds to avoid capturing "Yes?" TTS
                                        self.ignore_until = time.time() + 0.8
                                    callback(text.lower(), is_wake, is_dictation=False)
            except Exception as e:
                print(f"Microphone input failed: {e}")
                
        threading.Thread(target=_listen_loop, daemon=True).start()

    def stop_listening(self):
        self.is_listening = False
        
    def set_dictation_mode(self, active):
        self.in_dictation_mode = active
        if active:
            self.awaiting_command = True
            self.command_audio_buffer = bytearray()
            self.ignore_until = time.time() + 0.5
