import os
from dotenv import load_dotenv
from groq import Groq

class GroqJSON:
    def __init__(self):
        load_dotenv()
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise RuntimeError("Set GROQ_API_KEY in your local .env file.")
        self.client = Groq(api_key=key, timeout=60, max_retries=2)
        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

    def extract(self, target, prompts):
        system, user = prompts
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": user}],
            response_format={"type": "json_object"},
            temperature=0,
        )
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty LLM response")
        return target.model_validate_json(content)
