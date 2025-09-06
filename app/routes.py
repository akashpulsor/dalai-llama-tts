from flask import request, jsonify, Response
from .tts.synth import synthesize_speech
from .stt.transcribe import transcribe_audio
from .llm.client import LLMClient
from .session.manager import create_session, add_message, get_session_messages, end_session

def register_routes(app):

    @app.route("/tts", methods=["POST"])
    def tts_route():
        data = request.get_json()
        text = data.get("text")
        model = data.get("model")
        if not text: return jsonify({"error":"No text"}),400
        chunks = synthesize_speech(text, model=model)
        return jsonify({"chunks": chunks})

    @app.route("/stt", methods=["POST"])
    def stt_route():
        data = request.get_json()
        chunks = data.get("chunks")
        model = data.get("model")
        api_key = request.headers.get("X-API-Key")
        if not chunks and model != "whisper": return jsonify({"error":"No chunks"}),400
        text = transcribe_audio(chunks, model,api_key)
        return jsonify({"text": text})

    @app.route("/llm/stream", methods=["POST"])
    def llm_stream():
        data = request.get_json()
        prompt = data.get("prompt")
        session_id = data.get("session_id")
        model = data.get("model", "phi3:3.8b")
        api_key = request.headers.get("X-OpenAI-API-Key")

        if not session_id:
            session_id = create_session("user")  # anonymous user
        add_message(session_id, "user", prompt)
        session_messages = get_session_messages(session_id)

        client = LLMClient(model=model, api_key=api_key)

        def generate():
            for token in client.stream_response(prompt, session_messages):
                yield token
            # After 3 mins, session should end via separate endpoint
        return Response(generate(), mimetype="text/plain")

    @app.route("/session/end", methods=["POST"])
    def end_session_route():
        data = request.get_json()
        session_id = data.get("session_id")
        if not session_id: return jsonify({"error":"No session_id"}),400
        end_session(session_id)
        return jsonify({"status":"ended"})
