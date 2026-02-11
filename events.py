"""Event builders for Nova Sonic 2 bidirectional streaming."""

from config import AUDIO_INPUT_CONFIG, AUDIO_OUTPUT_CONFIG, INFERENCE_CONFIG


def session_start():
    return {"event": {"sessionStart": {"inferenceConfiguration": INFERENCE_CONFIG}}}


def prompt_start(prompt_name):
    return {
        "event": {
            "promptStart": {
                "promptName": prompt_name,
                "textOutputConfiguration": {"mediaType": "text/plain"},
                "audioOutputConfiguration": AUDIO_OUTPUT_CONFIG
            }
        }
    }


def content_start_text(prompt_name, content_name, interactive, role):
    return {
        "event": {
            "contentStart": {
                "promptName": prompt_name,
                "contentName": content_name,
                "type": "TEXT",
                "interactive": interactive,
                "role": role,
                "textInputConfiguration": {"mediaType": "text/plain"}
            }
        }
    }


def content_start_audio(prompt_name, content_name):
    return {
        "event": {
            "contentStart": {
                "promptName": prompt_name,
                "contentName": content_name,
                "type": "AUDIO",
                "interactive": True,
                "role": "USER",
                "audioInputConfiguration": AUDIO_INPUT_CONFIG
            }
        }
    }


def text_input(prompt_name, content_name, content):
    return {
        "event": {
            "textInput": {
                "promptName": prompt_name,
                "contentName": content_name,
                "content": content
            }
        }
    }


def audio_input(prompt_name, content_name, content):
    return {
        "event": {
            "audioInput": {
                "promptName": prompt_name,
                "contentName": content_name,
                "content": content
            }
        }
    }


def content_end(prompt_name, content_name):
    return {"event": {"contentEnd": {"promptName": prompt_name, "contentName": content_name}}}
