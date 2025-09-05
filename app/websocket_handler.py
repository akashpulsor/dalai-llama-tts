# websocket_handler.py
import asyncio
import json
import uuid
import base64
from fastapi import WebSocket
from .tts import synthesize_speech_stream
from .stt.transcribe import transcribe_stream_partial, transcribe_audio
from .llm import client as LLMClient

async def handle_websocket(websocket: WebSocket, db):
    """
    Handles a single WebSocket session for streaming STT + LLM + TTS.
    """
    await websocket.accept()
    session_id = str(uuid.uuid4())
    buffer_audio = b""

    try:
        while True:
            # Receive a message from client
            data_str = await websocket.receive_text()
            data = json.loads(data_str)

            # --- AUDIO CHUNK (STT) ---
            if "audio_chunk" in data:
                buffer_audio += base64.b64decode(data["audio_chunk"])

                # Determine which STT model to use
                stt_model = data.get("stt_model", "whisper")  # default to whisper
                openai_key = data.get("api_key")

                # Use OpenAI transcription for the full audio if chosen
                if stt_model == "openai":
                    if not openai_key:
                        await websocket.send_text(json.dumps({"type": "error", "data": "OpenAI API key required for openai STT"}))
                        continue
                    try:
                        partial_text = transcribe_audio([base64.b64encode(buffer_audio).decode("utf-8")], api_key=openai_key)
                        await websocket.send_text(json.dumps({"type": "stt", "data": partial_text}))
                        buffer_audio = b""  # reset after processing
                    except Exception as e:
                        await websocket.send_text(json.dumps({"type": "error", "data": str(e)}))
                        buffer_audio = b""
                else:
                    # Use Whisper streaming
                    async for partial_text in transcribe_stream_partial(buffer_audio, interval=0.5):
                        await websocket.send_text(
                            json.dumps({"type": "stt", "data": partial_text})
                        )
                    buffer_audio = b""  # reset after processing

            # --- TEXT PROMPT (LLM + TTS) ---
            elif "text_prompt" in data:
                user_message = data["text_prompt"]
                tts_model = data.get("tts_model", "pyttsx3")
                llm_model = data.get("llm_model", "phi3")  # default LLM model
                openai_key = data.get("api_key")

                # Initialize LLM client for this session
                llm_client = LLMClient(session_id, db, model=llm_model, openai_key=openai_key)

                # Stream tokens from LLM
                async for token in llm_client.stream_response(user_message):
                    await websocket.send_text(
                        json.dumps({"type": "token", "data": token})
                    )

                    # Stream TTS audio for each token
                    async for chunk in synthesize_speech_stream(token, tts_model=tts_model):
                        await websocket.send_text(
                            json.dumps({"type": "audio_chunk", "data": chunk})
                        )

            # --- END SESSION ---
            elif "end_session" in data:
                await llm_client.end_session()
                await websocket.send_text(json.dumps({"type": "info", "data": "Session ended"}))
                break

    except Exception as e:
        await websocket.send_text(json.dumps({"type": "error", "data": str(e)}))
    finally:
        await websocket.close()
