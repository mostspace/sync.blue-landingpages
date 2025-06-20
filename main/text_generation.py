from django.conf import settings
import openai


def generate_content(prompt_content, language="en"):
    openai.api_key = settings.OPENAI_API_KEY
    print("Using prompt: " + prompt_content)
    prompt_content += settings.OPENAI_BASE_PROMPT
    prompt_content += f"Please write the text in the language with langauge code '{language}'."

    response = openai.ChatCompletion.create(model=settings.OPENAI_GPT_MODEL,
                                            messages=[{"role": "user", "content": prompt_content}])

    generated_text = response["choices"][0]["message"]["content"].strip()
    print("Generated text: " + generated_text)
    return generated_text
