"""
Setup script to configure Groq API key as environment variable
Run this once to set up your API key
"""

import os

# Your Groq API key
GROQ_API_KEY = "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"

# Create .env file
env_content = f"GROQ_API_KEY={GROQ_API_KEY}\n"

try:
    with open('.env', 'w') as f:
        f.write(env_content)
    print("[OK] Created .env file with your Groq API key")
except Exception as e:
    print(f"[ERROR] Error creating .env file: {e}")
    print("\nYou can manually create a .env file with:")
    print(f"GROQ_API_KEY={GROQ_API_KEY}")

# Also set as Windows environment variable (for current session)
if os.name == 'nt':  # Windows
    os.environ['GROQ_API_KEY'] = GROQ_API_KEY
    print("\n[OK] Set GROQ_API_KEY for current session")
    print("\nTo make it permanent, add it to Windows Environment Variables:")
    print("1. Press Win+R, type 'sysdm.cpl', press Enter")
    print("2. Go to 'Advanced' tab > 'Environment Variables'")
    print("3. Add new User variable:")
    print(f"   Name: GROQ_API_KEY")
    print(f"   Value: {GROQ_API_KEY}")

print("\n[OK] Setup complete! You can now run voice_robot.py without entering the key.")

