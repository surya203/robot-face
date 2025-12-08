"""
Voice Robot Face - Complete Voice Interaction System
- Speech-to-Text (STT)
- Groq API LLM (Llama 70B)
- Text-to-Speech (TTS) with Lip Sync
- Face Recognition and Emotion Detection
"""

import pygame
import threading
import time
import queue
import os
from robo import RobotFace, WIDTH, HEIGHT, FPS
from face_recognition_emotion import FaceRecognitionEmotion, generate_cute_comment

# Initialize Pygame
pygame.init()

# Try to load from .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  

class VoiceRobot:
    def __init__(self, screen):
        self.screen = screen
        self.robot = RobotFace(screen)
        self.robot.set_expression("happy")
        
        # State management
        self.is_listening = False
        self.is_thinking = False
        self.is_speaking = False
        self.current_text = ""
        self.response_text = ""
        self.speaking_start_time = None  # Track when speaking started for timeout detection
        
        # Threading
        self.audio_queue = queue.Queue()
        self.response_queue = queue.Queue()
        self.tts_complete_event = threading.Event()  # Event to signal TTS completion
        
        # Groq API setup
        self.groq_api_key = None
        self.groq_client = None
        
        # Whisper model cache
        self.whisper_model = None
        
        # Face recognition and emotion detection
        self.face_detector = None
        self.face_detection_enabled = False
        self.last_emotion_comment_time = 0
        self.emotion_comment_cooldown = 5.0  # Seconds between emotion comments
        self.last_detected_emotion = None
        self.last_detected_name = None
        
    def setup_face_detection(self, camera_index=0):
        """Setup face recognition and emotion detection"""
        try:
            self.face_detector = FaceRecognitionEmotion(camera_index=camera_index)
            if self.face_detector.start_detection():
                self.face_detection_enabled = True
                print("✓ Face detection enabled")
                return True
            else:
                print("✗ Could not start face detection")
                return False
        except Exception as e:
            print(f"✗ Error setting up face detection: {e}")
            print("  Make sure camera is connected and OpenCV is installed")
            return False
    
    def setup_groq(self, api_key):
        """Setup Groq API client"""
        try:
            from groq import Groq
            self.groq_api_key = api_key
            self.groq_client = Groq(api_key=api_key)
            return True
        except ImportError:
            print("groq library not installed. Install with: pip install groq")
            return False
        except Exception as e:
            print(f"Error setting up Groq: {e}")
            return False
    
    def listen_to_speech(self):
        """Convert speech to text using Whisper"""
        try:
            import whisper
            import pyaudio
            import wave
            import numpy as np
        except ImportError as e:
            print(f"Required library not installed: {e}")
            print("Install with: pip install openai-whisper pyaudio numpy")
            return None
        
        try:
            # Load Whisper model (base model is a good balance of speed and accuracy)
            # First time will download the model (~140MB), then cache it
            if self.whisper_model is None:
                print("[Whisper] Loading Whisper model (first time may download ~140MB)...")
                self.whisper_model = whisper.load_model("base")
                print("[Whisper] Model loaded and cached successfully")
            else:
                print("[Whisper] Using cached Whisper model")
            
            model = self.whisper_model
            
            # Audio recording parameters
            CHUNK = 1024
            FORMAT = pyaudio.paInt16
            CHANNELS = 1
            RATE = 16000  # Whisper works best with 16kHz
            RECORD_SECONDS = 10  # Maximum recording time
            SILENCE_THRESHOLD = 500  # Adjust based on your environment
            SILENCE_DURATION = 1.5  # Seconds of silence to stop recording
            
            # Initialize PyAudio
            audio = pyaudio.PyAudio()
            
            print("🎤 Listening... Speak now!")
            print("   (Will stop automatically after silence or 10 seconds)")
            
            # Start recording
            stream = audio.open(format=FORMAT,
                              channels=CHANNELS,
                              rate=RATE,
                              input=True,
                              frames_per_buffer=CHUNK)
            
            frames = []
            silent_chunks = 0
            silent_chunks_threshold = int(SILENCE_DURATION * RATE / CHUNK)
            started = False
            
            # Record audio until silence detected or timeout
            for i in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
                data = stream.read(CHUNK, exception_on_overflow=False)
                frames.append(data)
                
                # Check for audio level
                audio_data = np.frombuffer(data, dtype=np.int16)
                audio_level = np.abs(audio_data).mean()
                
                if audio_level > SILENCE_THRESHOLD:
                    started = True
                    silent_chunks = 0
                elif started:
                    silent_chunks += 1
                    if silent_chunks > silent_chunks_threshold:
                        print("   Silence detected, stopping recording...")
                        break
            
            # Stop recording
            stream.stop_stream()
            stream.close()
            audio.terminate()
            
            if not started:
                print("✗ No speech detected. Please try again.")
                return None
            
            # Save recorded audio to temporary WAV file
            temp_file = "temp_audio.wav"
            wf = wave.open(temp_file, 'wb')
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(audio.get_sample_size(FORMAT))
            wf.setframerate(RATE)
            wf.writeframes(b''.join(frames))
            wf.close()
            
            # Transcribe with Whisper
            print("[Whisper] Processing speech...")
            result = model.transcribe(temp_file, language="en", fp16=False)
            text = result["text"].strip()
            
            # Clean up temporary file
            try:
                os.remove(temp_file)
            except:
                pass
            
            if text:
                print(f"✓ You said: {text}")
                return text
            else:
                print("✗ Could not understand audio. Please speak more clearly.")
                return None
                
        except Exception as e:
            print(f"✗ Error in speech recognition: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_llm_response(self, user_text):
        """Get response from Groq API Llama 70B model"""
        if not self.groq_client:
            return "Groq API not configured. Please set your API key."
        
        try:
            print("🤖 Sending to Groq API...")
            
            # Get current face/emotion context if available
            emotion_context = ""
            if self.face_detection_enabled and self.face_detector:
                detection = self.face_detector.get_current_detection()
                if detection['face_detected']:
                    name = detection.get('face_name', '')
                    emotion = detection.get('emotion', '')
                    if emotion:
                        emotion_context = f" The person in front of me ({name if name != 'Unknown' else 'a friend'}) looks {emotion}. "
            
            # Create chat completion
            chat_completion = self.groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a friendly and helpful AI assistant named AI Nestham, designed to interact with kids in a fun and educational way. Keep responses concise and conversational, under 100 words. Be warm, encouraging, and age-appropriate."
                    },
                    {
                        "role": "user",
                        "content": emotion_context + user_text
                    }
                ],
                model="llama-3.3-70b-versatile",  # Using Llama 70B model
                temperature=0.7,
                max_tokens=150,
                top_p=1,
            )
            
            response = chat_completion.choices[0].message.content
            print(f"✓ Got response from AI")
            return response
            
        except Exception as e:
            error_msg = f"Error getting LLM response: {str(e)}"
            print(f"✗ {error_msg}")
            return error_msg
    
    def speak_with_lip_sync(self, text):
        """Speak text with synchronized lip movements"""
        try:
            import pyttsx3
        except ImportError:
            print("pyttsx3 not installed. Install with: pip install pyttsx3")
            self.is_speaking = False  # Reset state on error
            return False
        
        if not text or len(text.strip()) == 0:
            print("No text to speak")
            self.is_speaking = False
            return False
        
        # Enable lip sync
        print("[speak_with_lip_sync] Starting TTS with lip sync")
        print(f"[speak_with_lip_sync] Current is_speaking state: {self.is_speaking}")
        self.robot.enable_lip_sync(True)
        
        # Initialize TTS engine
        engine = pyttsx3.init()
        
        # Configure voice properties - slower rate to match lip sync better
        engine.setProperty('rate', 120)  # Slower speed for better lip sync (was 150)
        engine.setProperty('volume', 0.9)  # Volume
        
        # Try to set a more natural voice
        voices = engine.getProperty('voices')
        if voices:
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
        
        # Reset TTS completion event
        self.tts_complete_event.clear()
        
        # Process text for lip sync - use shorter phoneme duration
        # The lip sync will be kept alive by the TTS thread until speech completes
        # Use a moderate duration that allows smooth animation
        phoneme_duration = 5  # Fixed duration - will be extended by TTS completion signal
        
        self.robot.speak_text(text, phoneme_duration=phoneme_duration)
        
        # Start TTS in a separate thread
        def tts_thread():
            print("[TTS Thread] Thread started")
            speech_finished = False
            
            def on_start(name):
                print(f"[TTS Thread] Speech started: {name}")
            
            def on_end(name, completed):
                nonlocal speech_finished
                print(f"[TTS Thread] Speech ended callback: {name}, completed: {completed}")
                speech_finished = True
                # Signal that TTS is complete
                print("[TTS Thread] TTS audio playback finished - setting completion event")
                self.tts_complete_event.set()
                print("[TTS Thread] Completion event set - is_speaking should be reset soon")
                
                # Small delay to let last viseme show
                time.sleep(0.2)
                
                # Reset states
                print("[TTS Thread] Resetting states after speech completion")
                try:
                    self.robot.enable_lip_sync(False)
                    print("[TTS Thread] Lip sync disabled")
                except Exception as e:
                    print(f"[TTS Thread] Error disabling lip sync: {e}")
                self.is_speaking = False
                self.speaking_start_time = None  # Clear the timestamp
                print(f"[TTS Thread] ✓ is_speaking set to False - ready for next interaction")
            
            def on_error(name, exception):
                print(f"[TTS Thread] TTS Error callback: {name}, {exception}")
                nonlocal speech_finished
                speech_finished = True
                self.tts_complete_event.set()
                try:
                    self.robot.enable_lip_sync(False)
                except:
                    pass
                self.is_speaking = False
                self.speaking_start_time = None  # Clear the timestamp
                print(f"[TTS Thread] ✓ Error handled - is_speaking set to False")
            
            try:
                # Create a fresh engine instance for this thread
                print("[TTS Thread] Initializing TTS engine...")
                thread_engine = pyttsx3.init()
                print("[TTS Thread] TTS engine initialized")
                
                # Connect callbacks to detect when speech actually finishes
                thread_engine.connect('started-utterance', on_start)
                thread_engine.connect('finished-utterance', on_end)
                thread_engine.connect('error', on_error)
                
                thread_engine.setProperty('rate', 120)  # Match the slower rate
                thread_engine.setProperty('volume', 0.9)
                
                # Try to set a more natural voice
                print("[TTS Thread] Setting voice properties...")
                voices = thread_engine.getProperty('voices')
                if voices:
                    for voice in voices:
                        if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                            thread_engine.setProperty('voice', voice.id)
                            break
                
                print(f"[TTS Thread] Starting to speak text: {text[:50]}...")
                thread_engine.say(text)
                print("[TTS Thread] Starting runAndWait() - completion will be detected via callback...")
                thread_engine.runAndWait()
                print("[TTS Thread] runAndWait() returned")
                
                # If we get here but speech_finished is False, something went wrong
                if not speech_finished:
                    print("[TTS Thread] WARNING: runAndWait() returned but speech_finished is False - forcing reset")
                    self.tts_complete_event.set()
                    try:
                        self.robot.enable_lip_sync(False)
                    except:
                        pass
                    self.is_speaking = False
                    self.speaking_start_time = None  # Clear the timestamp
                    print(f"[TTS Thread] ✓ Forced reset - is_speaking set to False")
                
            except Exception as e:
                print(f"✗ Error in TTS: {e}")
                import traceback
                traceback.print_exc()
                # Signal completion even on error
                self.tts_complete_event.set()
                try:
                    self.robot.enable_lip_sync(False)
                except:
                    pass
                self.is_speaking = False
                self.speaking_start_time = None  # Clear the timestamp
                print(f"[TTS Thread] ✓ Exception handled - is_speaking set to False")
        
        # Start TTS thread
        tts_thread_obj = threading.Thread(target=tts_thread)
        tts_thread_obj.daemon = True
        tts_thread_obj.start()
        
        return True
    
    def process_voice_interaction(self):
        """Complete voice interaction pipeline"""
        if self.is_listening or self.is_thinking or self.is_speaking:
            print("⚠ Already processing. Please wait...")
            print(f"[process_voice_interaction] State check - is_listening: {self.is_listening}, is_thinking: {self.is_thinking}, is_speaking: {self.is_speaking}")
            return
        
        self.is_listening = True
        self.current_text = ""
        self.response_text = ""  # Clear previous response
        
        def interaction_thread():
            try:
                # Step 1: Speech-to-Text
                print("Listening for your question...")
                user_text = self.listen_to_speech()
                self.is_listening = False
                
                if not user_text:
                    return
                
                self.current_text = user_text
                
                # Step 2: Get LLM response
                self.is_thinking = True
                print("Thinking...")
                response = self.get_llm_response(user_text)
                self.is_thinking = False
                
                if not response:
                    return
                
                self.response_text = response
                
                # Step 3: Text-to-Speech with lip sync
                self.is_speaking = True
                self.speaking_start_time = time.time()  # Record when speaking started
                print(f"[Interaction] Starting to speak: {response}")
                print(f"[Interaction] is_speaking set to True at {self.speaking_start_time}")
                self.speak_with_lip_sync(response)
                
            except Exception as e:
                print(f"✗ Error in interaction: {e}")
                # Reset all states on error
                self.is_listening = False
                self.is_thinking = False
                self.is_speaking = False
        
        # Start interaction thread
        interaction_thread_obj = threading.Thread(target=interaction_thread)
        interaction_thread_obj.daemon = True
        interaction_thread_obj.start()
    
    def check_and_comment_on_emotion(self):
        """Check for faces/emotions and make cute comments if appropriate"""
        if not self.face_detection_enabled or not self.face_detector:
            return
        
        if self.is_listening or self.is_thinking or self.is_speaking:
            return  # Don't interrupt ongoing interactions
        
        current_time = time.time()
        detection = self.face_detector.get_current_detection()
        
        if not detection['face_detected']:
            return
        
        emotion = detection.get('emotion')
        face_name = detection.get('face_name')
        
        # Check if enough time has passed since last comment
        if current_time - self.last_emotion_comment_time < self.emotion_comment_cooldown:
            return
        
        # Only comment if emotion changed or it's a new person
        if emotion and (emotion != self.last_detected_emotion or face_name != self.last_detected_name):
            # Update robot expression based on emotion
            self._update_robot_expression_from_emotion(emotion)
            
            # Generate and speak cute comment
            comment = generate_cute_comment(emotion, face_name if face_name != "Unknown" else None)
            
            # Speak the comment
            self.is_speaking = True
            self.speaking_start_time = time.time()
            self.speak_with_lip_sync(comment)
            
            self.last_emotion_comment_time = current_time
            self.last_detected_emotion = emotion
            self.last_detected_name = face_name
    
    def _update_robot_expression_from_emotion(self, emotion):
        """Update robot face expression based on detected emotion"""
        emotion_to_expression = {
            'happy': 'happy',
            'sad': 'sad',
            'angry': 'angry',
            'surprise': 'surprised',
            'fear': 'surprised',  # Use surprised for fear
            'neutral': 'happy',
            'disgust': 'confused'
        }
        
        expression = emotion_to_expression.get(emotion, 'happy')
        self.robot.set_expression(expression)


def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Voice Robot Face - AI Nestham")
    clock = pygame.time.Clock()
    
    voice_robot = VoiceRobot(screen)
    
    # Setup Groq API - Check environment variable first
    print("=" * 50)
    print("Voice Robot Face - Setup")
    print("=" * 50)
    
    # Try to get API key from environment variable
    api_key = os.getenv('GROQ_API_KEY', '').strip()
    
    if not api_key:
        # If not in environment, ask user
        api_key = input("Enter your Groq API key (or press Enter to skip): ").strip()
    
    if api_key:
        if voice_robot.setup_groq(api_key):
            print("✓ Groq API configured successfully!")
        else:
            print("✗ Failed to configure Groq API")
    else:
        print("⚠ Groq API not configured. LLM features will not work.")
        print("  Set GROQ_API_KEY environment variable or get your API key from: https://console.groq.com/")
    
    # Setup face detection
    print("\n" + "=" * 50)
    print("Face Recognition Setup")
    print("=" * 50)
    try:
        camera_index = int(input("Enter camera index (default 0, press Enter for default): ") or "0")
        if voice_robot.setup_face_detection(camera_index=camera_index):
            print("✓ Face detection ready! The robot will make cute comments about faces!")
        else:
            print("⚠ Face detection not available. Continuing without it.")
    except ValueError:
        print("⚠ Invalid camera index. Continuing without face detection.")
    except KeyboardInterrupt:
        print("\n⚠ Skipping face detection setup.")
    
    print("\nPress 'T' to start voice interaction")
    print("Press 'F' to register a new face")
    print("Press 'ESC' to exit\n")
    
    font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 24)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:
                    # Start voice interaction
                    voice_robot.process_voice_interaction()
                elif event.key == pygame.K_f:
                    # Register new face
                    if voice_robot.face_detection_enabled and voice_robot.face_detector:
                        def register_face_thread():
                            detection = voice_robot.face_detector.get_current_detection()
                            if detection['face_detected']:
                                print("\n" + "="*50)
                                name = input("Enter name for this face: ").strip()
                                if name:
                                    # Wait a moment to get a good face capture
                                    print("Capturing face... (stay still for 2 seconds)")
                                    time.sleep(2)
                                    
                                    # Capture the face image
                                    face_image = voice_robot.face_detector.capture_current_face()
                                    if face_image is not None:
                                        # Register the face
                                        if voice_robot.face_detector.register_face(name, face_image):
                                            print(f"✓ Face registration completed for {name}")
                                            print("  The robot will now recognize this face!")
                                            
                                            # Make a cute comment
                                            voice_robot.is_speaking = True
                                            voice_robot.speaking_start_time = time.time()
                                            greeting = f"Hello {name}! Nice to meet you! I'll remember your face!"
                                            voice_robot.speak_with_lip_sync(greeting)
                                        else:
                                            print("✗ Failed to register face. Please try again.")
                                    else:
                                        print("✗ Could not capture face. Please try again.")
                                else:
                                    print("No name provided")
                            else:
                                print("No face detected. Please position yourself in front of the camera.")
                        
                        reg_thread = threading.Thread(target=register_face_thread, daemon=True)
                        reg_thread.start()
                    else:
                        print("Face detection not enabled")
                elif event.key == pygame.K_r:
                    # Manual reset if stuck
                    print("⚠ Manual reset triggered")
                    voice_robot.is_listening = False
                    voice_robot.is_thinking = False
                    voice_robot.is_speaking = False
                    voice_robot.speaking_start_time = None
                    voice_robot.robot.enable_lip_sync(False)
                    voice_robot.tts_complete_event.clear()
                elif event.key == pygame.K_ESCAPE:
                    running = False
        
        # Update robot animations
        voice_robot.robot.update()
        
        # Check for faces/emotions and make cute comments
        voice_robot.check_and_comment_on_emotion()
        
        # Check if TTS is complete and disable lip sync exactly when speech finishes
        if voice_robot.is_speaking and voice_robot.tts_complete_event.is_set():
            # TTS finished - disable lip sync immediately and reset speaking state
            print("[Main Loop] TTS completion detected - resetting speaking state")
            voice_robot.robot.enable_lip_sync(False)
            voice_robot.is_speaking = False  # Reset speaking state to allow next interaction
            voice_robot.speaking_start_time = None  # Clear the timestamp
            print(f"[Main Loop] is_speaking reset to False - ready for next interaction")
            voice_robot.tts_complete_event.clear()
            print("[Main Loop] TTS completion event cleared")
        
        # Timeout fallback: if speaking has been going on for more than 30 seconds, force reset
        if voice_robot.is_speaking and voice_robot.speaking_start_time:
            elapsed_time = time.time() - voice_robot.speaking_start_time
            if elapsed_time > 30:  # 30 second timeout
                print(f"[Main Loop] TIMEOUT: Speaking has been active for {elapsed_time:.1f} seconds - forcing reset")
                voice_robot.robot.enable_lip_sync(False)
                voice_robot.is_speaking = False
                voice_robot.speaking_start_time = None
                voice_robot.tts_complete_event.set()  # Set event to clear it
                voice_robot.tts_complete_event.clear()
                print("[Main Loop] State reset due to timeout - ready for next interaction")
        
        # Draw everything
        screen.fill((255, 255, 255))
        voice_robot.robot.draw_face()
        
        # Draw status text
        status_y = 30
        if voice_robot.is_listening:
            status_text = font.render("🎤 Listening...", True, (0, 150, 0))
            screen.blit(status_text, (WIDTH // 2 - 100, status_y))
        elif voice_robot.is_thinking:
            status_text = font.render("🤔 Thinking...", True, (0, 100, 200))
            screen.blit(status_text, (WIDTH // 2 - 100, status_y))
        elif voice_robot.is_speaking:
            status_text = font.render("🗣️ Speaking...", True, (200, 0, 0))
            screen.blit(status_text, (WIDTH // 2 - 100, status_y))
        else:
            status_text = font.render("Ready", True, (100, 100, 100))
            screen.blit(status_text, (WIDTH // 2 - 50, status_y))
        
        # Draw user text
        if voice_robot.current_text:
            user_text_surface = small_font.render(f"You: {voice_robot.current_text}", True, (50, 50, 50))
            screen.blit(user_text_surface, (10, 70))
        
        # Draw response text
        if voice_robot.response_text:
            # Wrap text if too long
            response_lines = []
            words = voice_robot.response_text.split()
            current_line = "AI Nestham: "
            for word in words:
                test_line = current_line + word + " "
                if small_font.size(test_line)[0] < WIDTH - 20:
                    current_line = test_line
                else:
                    response_lines.append(current_line)
                    current_line = word + " "
            if current_line:
                response_lines.append(current_line)
            
            y_offset = 100
            for line in response_lines:
                response_surface = small_font.render(line, True, (0, 100, 200))
                screen.blit(response_surface, (10, y_offset))
                y_offset += 25
        
        # Draw face detection status
        if voice_robot.face_detection_enabled and voice_robot.face_detector:
            detection = voice_robot.face_detector.get_current_detection()
            if detection['face_detected']:
                face_info = f"Face: {detection.get('face_name', 'Unknown')}"
                if detection.get('emotion'):
                    face_info += f" | Emotion: {detection.get('emotion')}"
                face_text = small_font.render(face_info, True, (0, 150, 0))
                screen.blit(face_text, (10, HEIGHT - 100))
        
        # Draw instructions
        instructions = [
            "T: Start voice interaction",
            "F: Register new face",
            "R: Reset if stuck",
            "ESC: Exit"
        ]
        y_offset = HEIGHT - 50
        for instruction in instructions:
            inst_text = small_font.render(instruction, True, (150, 150, 150))
            screen.blit(inst_text, (10, y_offset))
            y_offset += 25
        
        pygame.display.flip()
        clock.tick(FPS)
    
    # Cleanup
    if voice_robot.face_detection_enabled and voice_robot.face_detector:
        voice_robot.face_detector.stop_detection()
    
    pygame.quit()


if __name__ == "__main__":
    main()

