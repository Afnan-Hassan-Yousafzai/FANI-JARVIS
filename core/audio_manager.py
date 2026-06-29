import os
import asyncio
import socket
import speech_recognition as sr
import edge_tts
import pygame

class AudioManager:
    """Handles STT (Speech-to-Text) and TTS (Text-to-Speech) for FANI JARVIS."""
    
    def __init__(self):
        # Audio play karne ke liye engine initialize karna
        pygame.mixer.init()
        self.recognizer = sr.Recognizer()
        # 🔴 NAYI LINE: 1.5 second tak wait karega chup hone par, baat nahi kaatega
        self.recognizer.pause_threshold = 1

    def is_online(self) -> bool:
        """Ping check to determine if Cloud APIs can be used."""
        try:
            # Google DNS server par ping bhej kar check karna
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            return True
        except OSError:
            return False

    def _speak_offline_windows(self, text: str):
        """Speak using the built-in Windows SAPI voice when offline."""
        try:
            import win32com.client

            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            speaker.Rate = 0
            speaker.Volume = 100
            speaker.Speak(text)
        except Exception as e:
            print(f"[Audio Error] Offline TTS failed: {e}")

    async def speak(self, text: str):
        if not text: return # Khali text mat bolo

        if not self.is_online():
            print("[Audio] Using Offline TTS (Windows SAPI)...")
            await asyncio.to_thread(self._speak_offline_windows, text)
            return

        print("[Audio] Using Cloud TTS (Edge)...")

        voice = "en-GB-RyanNeural"  # PURE JARVIS VOICE
        rate = "+20%"    # Speed 20% taiz kar di
        pitch = "-10Hz"  # Aawaz thodi bhaari aur robotic kar di
        output_file = "temp_response.mp3"

        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await communicate.save(output_file)

            pygame.mixer.music.load(output_file)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.5)

        except Exception as e:
            print(f"[Audio Error] Cloud TTS failed: {e}")
        finally:
            pygame.mixer.music.unload()
            if os.path.exists(output_file):
                os.remove(output_file)

    def listen(self) -> str:
        """Listens to the microphone and returns recognized text."""
        with sr.Microphone() as source:
            print("\n[Audio] Adjusting for background noise... (1 second)")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            print("[Audio] Listening... FANI JARVIS is hearing you.")
            try:
                # Maximum 5 second wait karega bolna shuru karne ke liye
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=15)
                
                if self.is_online():
                    print("[Audio] Processing Speech...")
                    # Google API use karke speech ko text mein convert karna
                    # 🔴 NAYI LINE: ur-PK hata kar en-US (US English) ya en-IN (Indian English) kar diya
                    # en-IN isliye behtar hai kyunke yeh hamare accent ko best samajhta hai
                    text = self.recognizer.recognize_google(audio, language="en-IN") 
                    return text
                else:
                    print("[System] Offline Mode Detected: Audio STT Fallback missing.")
                    # Yahan aage chalkar hum Whisper local STT plugin attach karenge
                    return ""
                    
            except sr.WaitTimeoutError:
                # Agar user ne kuch nahi bola
                return ""
            except sr.UnknownValueError:
                print("[Audio] Sorry, could not understand the audio.")
                return ""
            except Exception as e:
                print(f"[Audio Error]: {e}")
                return ""