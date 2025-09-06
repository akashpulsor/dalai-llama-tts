# llm_client.py
import os
import logging
import ollama
import importlib

from ..config import OLLAMA_SERVER_URL  # add this to your config.py

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class LLMClient:
    """
    Client for streaming responses from Ollama (local) or OpenAI (if API key provided).
    """

    def __init__(self, model="phi3:3.8b", api_key=None):
        self.model = model
        self.api_key = api_key
        os.environ["OLLAMA_API"] = OLLAMA_SERVER_URL

        if self.api_key:
            try:
                openai = importlib.import_module("openai")
                openai.api_key = self.api_key
            except ImportError:
                logging.error("OpenAI library not installed. Run: pip install openai")

    def stream_response(self, prompt, session_messages):
        """
        Stream tokens from the selected LLM.

        Args:
            prompt (str): User prompt (for OpenAI compatibility)
            session_messages (list): Conversation history

        Yields:
            str: streamed text tokens
        """
        if self.api_key is None:
            # Use Ollama
            try:
                logging.info(f"Streaming from Ollama ({self.model}) at {OLLAMA_SERVER_URL}")
                response = ollama.chat(
                    model=self.model,
                    messages=session_messages,
                    stream=True
                )

                for chunk in response:
                    delta = chunk['message'].get('content')
                    if delta:
                        yield delta

            except ollama._types.ResponseError as e:
                logging.error(f"Ollama error: {e}")
                yield ("Error: Could not connect to Ollama. "
                       "Ensure the server is running and the model is pulled (`ollama pull phi3:3.8b`).")
            except Exception as e:
                logging.error(f"Unexpected Ollama error: {e}")
                yield "Unexpected error with Ollama. Please try again later."

        else:
            # Use OpenAI
            try:
                openai = importlib.import_module("openai")
                response = openai.ChatCompletion.create(
                    model=self.model,
                    messages=session_messages,
                    stream=True
                )
                for event in response:
                    delta = event["choices"][0]["delta"].get("content")
                    if delta:
                        yield delta

            except Exception as e:
                logging.error(f"OpenAI streaming error: {e}")
                yield "Error with OpenAI client. Check your API key and connection."


# Example usage
if __name__ == "__main__":
    #os.environ["OLLAMA_API"] = OLLAMA_SERVER_URL
    client = LLMClient(model="phi3:3.8b")
    conversation_history = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Tell me a short story about a brave knight."},
    ]

    print("Streaming response from Ollama:")
    for token in client.stream_response("Tell me a short story about a brave knight.", conversation_history):
        print(token, end='', flush=True)
