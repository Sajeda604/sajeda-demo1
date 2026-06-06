import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "phi3:mini"

session = requests.Session()
session.trust_env = False


def generate(text):
    print(f"[LLM] 🧠 السؤال: {text}")

    prompt = f"""
أنت مساعد ذكي عربي.

القواعد:
- أجب باللغة العربية فقط.
- لا تخلط العربية بالإنجليزية.
- اجعل الإجابات قصيرة وطبيعية.
- إذا قال المستخدم "ما أخبارك" أو "كيفك" فأجب بشكل ودي وطبيعي.
- لا تخترع معلومات غير موجودة في السؤال.

المستخدم:
{text}

المساعد:
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "num_predict": 80
        }
    }

    response = session.post(
        OLLAMA_URL,
        json=payload,
        timeout=300,
        proxies={"http": None, "https": None}
    )

    response.raise_for_status()

    reply = response.json()["response"].strip()

    print(f"[LLM] ✅ الرد: {reply}")

    return reply