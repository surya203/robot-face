# Voice Robot Face - Complete Voice Interaction System

A cute robot face with full voice interaction capabilities:
- 🎤 **Speech-to-Text**: Converts your speech to text
- 🤖 **Groq API Integration**: Uses Llama 70B model for intelligent responses
- 🗣️ **Text-to-Speech**: Converts responses to speech
- 👄 **Lip Sync**: Mouth movements match the speech perfectly

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note for Windows**: If `pyaudio` installation fails, you may need to install it manually:
```bash
pip install pipwin
pipwin install pyaudio
```

Or download the wheel file from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio

### 2. Get Groq API Key

1. Go to https://console.groq.com/
2. Sign up or log in
3. Create an API key
4. Copy your API key

### 3. Run the Program

```bash
python voice_robot.py
```

When prompted, enter your Groq API key.

## Usage

1. **Press 'T'**: Start voice interaction
   - The robot will listen for your question
   - Speak clearly into your microphone
   - Wait for the response

2. **Press 'ESC'**: Exit the program

## How It Works

1. **Speech Recognition**: Uses Google Speech Recognition API (works offline after initial setup)
2. **LLM Processing**: Sends your text to Groq API (Llama 70B model)
3. **Response Generation**: Gets intelligent response from the AI
4. **Lip Sync**: Mouth movements are synchronized with the speech
5. **Text-to-Speech**: Converts the response to natural speech

## Features

- ✅ Real-time speech recognition
- ✅ Groq API integration with Llama 70B
- ✅ Synchronized lip movements
- ✅ Cute robot face with multiple expressions
- ✅ Visual status indicators (Listening, Thinking, Speaking)

## Troubleshooting

### Microphone Issues
- Make sure your microphone is connected and working
- Check microphone permissions in system settings
- Try speaking louder or closer to the microphone

### API Issues
- Verify your Groq API key is correct
- Check your internet connection
- Make sure you have API credits/quota available

### Audio Issues
- Install `pyaudio` properly (see setup instructions)
- Check your system audio settings
- Try running as administrator (Windows)

## Configuration

You can modify the following in `voice_robot.py`:
- Speech rate: Change `engine.setProperty('rate', 150)` (default: 150 WPM)
- Voice selection: Modify voice selection logic
- LLM model: Change `model="llama-3.1-70b-versatile"` to use different models
- Response length: Adjust `max_tokens=150` for longer/shorter responses

## Example Interaction

**You**: "Hello, what's your name?"
**AI Nestham**: "Hello! My name is AI Nestham. I'm a friendly AI assistant. How can I help you today?"

The robot's mouth will animate to match each sound in the response!

