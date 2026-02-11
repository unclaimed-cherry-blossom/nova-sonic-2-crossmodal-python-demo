"""Nova Sonic 2 crossmodal client for text-to-speech."""

import asyncio
import json
import uuid
import base64
import os

from aws_sdk_bedrock_runtime.client import BedrockRuntimeClient, InvokeModelWithBidirectionalStreamOperationInput
from aws_sdk_bedrock_runtime.models import InvokeModelWithBidirectionalStreamInputChunk, BidirectionalInputPayloadPart
from aws_sdk_bedrock_runtime.config import Config
from smithy_aws_core.identity.environment import EnvironmentCredentialsResolver

from config import MODEL_ID, REGION
import events


def setup_credentials_from_profile(profile_name=None):
    """Load credentials from AWS profile if env vars not set."""
    if os.environ.get("AWS_ACCESS_KEY_ID"):
        return
    try:
        import boto3
        profile = profile_name or os.environ.get("AWS_PROFILE")
        if profile:
            session = boto3.Session(profile_name=profile)
            creds = session.get_credentials()
            os.environ["AWS_ACCESS_KEY_ID"] = creds.access_key
            os.environ["AWS_SECRET_ACCESS_KEY"] = creds.secret_key
            if creds.token:
                os.environ["AWS_SESSION_TOKEN"] = creds.token
    except Exception:
        pass


class NovaSonicCrossmodal:
    def __init__(self, profile_name=None):
        setup_credentials_from_profile(profile_name)
        config = Config(
            endpoint_uri=f"https://bedrock-runtime.{REGION}.amazonaws.com",
            region=REGION,
            aws_credentials_identity_resolver=EnvironmentCredentialsResolver(),
        )
        self.client = BedrockRuntimeClient(config=config)
        self.stream = None
        self.is_active = False
        self.audio_chunks = []
        self.text_response = []
        self.done = asyncio.Event()

    async def _send(self, event_data):
        chunk = InvokeModelWithBidirectionalStreamInputChunk(
            value=BidirectionalInputPayloadPart(bytes_=json.dumps(event_data).encode())
        )
        await self.stream.input_stream.send(chunk)

    async def _receive_loop(self):
        while self.is_active:
            try:
                output = await self.stream.await_output()
                result = await output[1].receive()
                if not (result.value and result.value.bytes_):
                    continue
                data = json.loads(result.value.bytes_.decode())
                event = data.get("event", {})

                if "audioOutput" in event:
                    self.audio_chunks.append(base64.b64decode(event["audioOutput"]["content"]))
                elif "textOutput" in event:
                    if event["textOutput"].get("role") == "ASSISTANT":
                        self.text_response.append(event["textOutput"].get("content", ""))
                elif "contentEnd" in event:
                    if event["contentEnd"].get("stopReason") == "END_TURN":
                        self.done.set()
            except Exception as e:
                if "Timed out" not in str(e):
                    print(f"Error: {e}")
                break

    async def _keepalive_loop(self, prompt_name, audio_content_id, silent_audio):
        while self.is_active and not self.done.is_set():
            await self._send(events.audio_input(prompt_name, audio_content_id, silent_audio))
            await asyncio.sleep(0.1)

    async def speak(self, text, system_prompt="You are a helpful assistant. Keep responses short."):
        self.stream = await self.client.invoke_model_with_bidirectional_stream(
            InvokeModelWithBidirectionalStreamOperationInput(model_id=MODEL_ID)
        )
        self.is_active = True

        prompt_name = str(uuid.uuid4())
        sys_id, audio_id, text_id = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
        silent_audio = base64.b64encode(bytes(1024)).decode()

        receiver = asyncio.create_task(self._receive_loop())

        # Setup session
        await self._send(events.session_start())
        await self._send(events.prompt_start(prompt_name))

        # System prompt
        await self._send(events.content_start_text(prompt_name, sys_id, False, "SYSTEM"))
        await self._send(events.text_input(prompt_name, sys_id, system_prompt))
        await self._send(events.content_end(prompt_name, sys_id))

        # Audio stream (required for crossmodal)
        await self._send(events.content_start_audio(prompt_name, audio_id))
        for _ in range(5):
            await self._send(events.audio_input(prompt_name, audio_id, silent_audio))
            await asyncio.sleep(0.03)

        # Text input (triggers speech)
        await self._send(events.content_start_text(prompt_name, text_id, True, "USER"))
        await self._send(events.text_input(prompt_name, text_id, text))
        await self._send(events.content_end(prompt_name, text_id))

        keepalive = asyncio.create_task(self._keepalive_loop(prompt_name, audio_id, silent_audio))

        try:
            await asyncio.wait_for(self.done.wait(), timeout=30.0)
        except asyncio.TimeoutError:
            print("Timeout waiting for response")

        self.is_active = False
        keepalive.cancel()
        receiver.cancel()
        await self.stream.input_stream.close()

        return "".join(self.text_response), b"".join(self.audio_chunks)
