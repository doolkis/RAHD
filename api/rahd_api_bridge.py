import os, openai
from dotenv import load_dotenv
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

def query_openai(prompt: str, model="gpt-4", temperature=0.7, max_tokens=512):
    if not openai.api_key:
        raise ValueError("Hiányzik az OPENAI_API_KEY. Ellenőrizd a .env fájlt.")
    try:
        response = openai.ChatCompletion.create(
            model=model,
            messages=[{"role":"system","content":"Légy hasznos asszisztens."},
                      {"role":"user","content":prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"[API Hiba]: {e}"
