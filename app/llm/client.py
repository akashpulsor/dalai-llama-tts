import openai, time

class LLMClient:
    def __init__(self, model="phi3", api_key=None):
        self.model = model
        self.api_key = api_key
        if model != "dalai-llama" and api_key:
            openai.api_key = api_key

    def stream_response(self, prompt, session_messages):
        if self.model == "phi3":
            # Simulated streaming
            for token in "This is a streamed response from Phi3.".split():
                yield token + " "
                time.sleep(0.05)
        else:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=session_messages,
                stream=True
            )
            for event in response:
                delta = event["choices"][0]["delta"].get("content")
                if delta:
                    yield delta
