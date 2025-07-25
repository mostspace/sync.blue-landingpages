from django.conf import settings
from openai import OpenAI


def generate_content(prompt_content, language="en"):
    openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    print("Using prompt: " + prompt_content)
    prompt_content += settings.OPENAI_BASE_PROMPT
    prompt_content += f"Please write the text in the language with language code '{language}'."

    response = openai_client.chat.completions.create(model=settings.OPENAI_GPT_MODEL,
                                                     messages=[{"role": "user", "content": prompt_content}])

    generated_text = response.choices[0].message.content.strip()
    print("Generated text: " + generated_text)
    return generated_text
