from dotenv import load_dotenv
load_dotenv()
import os
from urllib.parse import urlparse

from google import genai
from tavily import TavilyClient


# Trusted medical websites
TRUSTED_DOMAINS = [
    "who.int",
    "medlineplus.gov",
    "mayoclinic.org",
    "nhs.uk",
    "nih.gov",
    "niddk.nih.gov",
    "cdc.gov"
]


# Check whether a source is trusted
def is_trusted_source(url):

    try:
        hostname = urlparse(url).hostname or ""
        hostname = hostname.lower()

        return any(
            hostname == domain or hostname.endswith("." + domain)
            for domain in TRUSTED_DOMAINS
        )

    except Exception:
        return False


# Search external medical information
def retrieve_medical_information(question, top_k=3):

    question = question.strip()

    if not question:
        return []

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        print("Tavily API key is missing.")
        return []

    search_client = TavilyClient(api_key=api_key)

    search_query = (
        question +
        " medical health information symptoms causes prevention"
    )

    try:

        response = search_client.search(
            query=search_query,
            search_depth="basic",
            max_results=top_k * 2,
            include_domains=TRUSTED_DOMAINS
        )

        results = []

        for item in response.get("results", []):

            url = item.get("url", "")

            if not is_trusted_source(url):
                continue

            content = item.get("content", "")

            if not content:
                continue

            results.append({
                "title": item.get("title", "Medical Information"),
                "content": content[:1800],
                "source": urlparse(url).hostname,
                "url": url
            })

            if len(results) >= top_k:
                break

        return results

    except Exception as error:

        print("External medical search error:", error)

        return []


# Generate a structured medical answer using Gemini
def generate_medical_answer(question, sources):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is not configured.")

    if not sources:
        return "I couldn't find reliable medical information for your question."

    client = genai.Client(api_key=api_key)

    source_information = ""

    for index, source in enumerate(sources, start=1):

        source_information += f"""
Source {index}
Title: {source['title']}
Information: {source['content']}
Website: {source['url']}

"""

    prompt = f"""
You are SmartCare Hospital's AI Medical Information Assistant.

Answer the patient's question using the medical information supplied below.

PATIENT QUESTION:
{question}

RELIABLE MEDICAL INFORMATION:
{source_information}

IMPORTANT ANSWER FORMAT:

Use the following structure:

SHORT ANSWER:
Give a simple explanation in 1 or 2 sentences.

KEY POINTS:
• Give important information as bullet points.
• Explain symptoms, causes or risk factors when relevant.
• Keep each point short and clear.

WHAT YOU CAN DO:
• Give practical general health advice.
• Use numbered steps when explaining prevention or healthy habits.
• Include this section only when relevant.

WHEN TO SEEK MEDICAL HELP:
• Explain when the patient should consult a healthcare professional.
• Mention urgent warning signs when relevant.

IMPORTANT RULES:

1. Use simple English.
2. Keep the answer concise and easy to understand.
3. Do not write long paragraphs.
4. Use bullet points wherever possible.
5. Do not diagnose the patient.
6. Do not prescribe medicines or dosages.
7. Do not invent medical facts.
8. Use only the supplied medical information.
9. If information is insufficient, clearly mention it.
10. Provide general medical information only.
11. Do not claim that you are a doctor.

Return a properly formatted answer with clear headings and line breaks.
"""

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={
                "max_output_tokens": 500
            }
        )

        if response.text:
            return response.text.strip()

        return "Sorry, I couldn't generate an answer. Please try again."

    except Exception as error:

        print("Gemini API error:", error)

        return (
            "Our AI medical assistant is temporarily unavailable. "
            "Please try again shortly."
        )

    finally:

        client.close()