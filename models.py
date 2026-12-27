import os
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
models = client.models.list().data

print(f"Total available models: {len(models)}")
for model in models:
    print(f"- {model.id} (Active: {model.active})")

