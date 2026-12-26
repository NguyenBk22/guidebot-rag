import sys

from google import genai
from google.genai import types

from config import API_KEY
from upload import get_store

MODEL = "gemini-3.8-flash"

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""


def source_urls(response):
    """Return the article URLs of the retrieved chunks, without duplicates."""
    candidates = response.candidates or []
    grounding = candidates[0].grounding_metadata if candidates else None    
    urls = []
    for chunk in (grounding and grounding.grounding_chunks) or []:
        context = chunk.retrieved_context
        for item in (context and context.custom_metadata) or []:
            if item.key == "source_url" and item.string_value not in urls:
                urls.append(item.string_value)
    return urls


def ask(question):
    client = genai.Client(api_key=API_KEY)
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[types.Tool(file_search=types.FileSearch(
                file_search_store_names=[get_store(client)]))],
        ),
    )
    answer = response.text or ""
    print(answer)

    # Add missing citations, keeping the total at 3 or fewer
    slots = max(0, 3 - answer.count("Article URL:"))
    for url in [u for u in source_urls(response) if u not in answer][:slots]:
        print(f"Article URL: {url}")


if __name__ == "__main__":
    ask(" ".join(sys.argv[1:]) or "How do I add a YouTube video?")