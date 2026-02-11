"""Audio configuration constants for Nova Sonic 2."""

MODEL_ID = "amazon.nova-2-sonic-v1:0"
REGION = "us-east-1"

AUDIO_INPUT_CONFIG = {
    "mediaType": "audio/lpcm",
    "sampleRateHertz": 16000,
    "sampleSizeBits": 16,
    "channelCount": 1,
    "audioType": "SPEECH",
    "encoding": "base64"
}

AUDIO_OUTPUT_CONFIG = {
    "mediaType": "audio/lpcm",
    "sampleRateHertz": 24000,
    "sampleSizeBits": 16,
    "channelCount": 1,
    "voiceId": "matthew",
    "encoding": "base64",
    "audioType": "SPEECH"
}

INFERENCE_CONFIG = {
    "maxTokens": 1024,
    "topP": 0.95,
    "temperature": 0.7
}
