#!/usr/bin/env python3
"""
Nova Sonic 2 Crossmodal Demo - Text to Speech

Usage:
    python main.py "Your text here"
    python main.py  # defaults to "hi"

Environment:
    AWS_PROFILE or AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY must be set
"""

import asyncio
import sys
from client import NovaSonicCrossmodal


async def main():
    text = sys.argv[1] if len(sys.argv) > 1 else "hi"
    print(f"Input: {text}")
    print("Creating stream...")

    client = NovaSonicCrossmodal()
    text_response, audio_data = await client.speak(text)

    print(f"\nResponse: {text_response}")

    if audio_data:
        with open("output.raw", "wb") as f:
            f.write(audio_data)
        duration = len(audio_data) / (24000 * 2)
        print(f"Audio: {len(audio_data)} bytes ({duration:.1f}s)")
        print("Saved: output.raw")
        print("Play:  ffplay -f s16le -ar 24000 -ac 1 output.raw")
        print("WAV:   ffmpeg -f s16le -ar 24000 -ac 1 -i output.raw output.wav")
    else:
        print("No audio received")


if __name__ == "__main__":
    asyncio.run(main())
