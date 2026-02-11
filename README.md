# Nova Sonic 2 Crossmodal Python Demo

Demonstrates Amazon Nova Sonic 2's **crossmodal capability**: sending text input and receiving audio (speech) output without microphone input.

## Problem Statement

Nova Sonic 2 is primarily a speech-to-speech model, but it supports a "crossmodal" feature allowing text-triggered audio responses. This is useful for:

- Generating personalized voice greetings
- Text-to-speech without separate TTS services
- "Speaks first" conversational patterns

The challenge: the API requires an active audio input stream even when using text input. This demo shows the correct event sequence.

## Key Insight

The crossmodal flow requires:

1. Open an audio content stream (`contentStart` with `type: "AUDIO"`, `role: "USER"`)
2. Send silent audio frames to keep the stream alive
3. Send text input (`contentStart` with `type: "TEXT"`, `interactive: true`, `role: "USER"`)
4. Continue sending silent audio while waiting for the response

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Configure AWS credentials
export AWS_ACCESS_KEY_ID=...
export AWS_SECRET_ACCESS_KEY=...
export AWS_REGION=us-east-1

# Run
python main.py "Hello, tell me a joke"

# Convert output to WAV
ffmpeg -f s16le -ar 24000 -ac 1 -i output.raw output.wav
```

## File Structure

- `config.py` - Audio and model configuration
- `events.py` - Event builders for the streaming protocol
- `client.py` - Crossmodal client implementation
- `main.py` - CLI entry point

## Requirements

- Python 3.9+
- AWS account with Bedrock access
- Nova Sonic 2 model enabled in us-east-1

## References

- [AWS Blog: Amazon Nova Sonic 2 (Dec 2025)](https://aws.amazon.com/blogs/aws/amazon-nova-sonic-2/)
- [Nova Sonic Speaks First Sample](https://github.com/aws-samples/amazon-nova-samples/tree/main/speech-to-speech/amazon-nova-2-sonic/repeatable-patterns/nova-sonic-speaks-first)
- [Nova Sonic Python Workshop](https://github.com/aws-samples/amazon-nova-samples/tree/main/speech-to-speech/amazon-nova-2-sonic/workshops/python-server)
