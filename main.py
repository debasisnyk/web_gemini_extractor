# =========================================
# SIMPLE INTERNET AI AGENT
# =========================================

import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

# =========================================
# LOAD ENV VARIABLES
# =========================================

load_dotenv()

# =========================================
# CREATE CLIENT
# =========================================

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found")


client = genai.Client(
    api_key=api_key
)

# =========================================
# JSON SCHEMA
# =========================================

SEARCH_SCHEMA = {
    "type": "object",

    "properties": {

        "topic": {
            "type": "string"
        },

        "summary": {
            "type": "string"
        },

        "important_points": {
            "type": "array",

            "items": {
                "type": "string"
            }
        },

        "companies": {
            "type": "array",

            "items": {
                "type": "string"
            }
        }
    },

    "required": [
        "topic",
        "summary",
        "important_points",
        "companies"
    ]
}

# =========================================
# USER QUESTION
# =========================================

user_question = input("Ask something: ")

# =========================================
# STEP 1:
# SEARCH INTERNET
# =========================================

search_prompt = f"""
Search the internet and answer this question:

{user_question}
"""

print("\nSearching Google...\n")

search_response = client.models.generate_content(

    model="gemini-2.5-flash",
    contents=search_prompt,
    config=types.GenerateContentConfig(

        tools=[
            types.Tool(
                google_search=types.GoogleSearch()
            )
        ]
    )
)

# =========================================
# RAW SEARCH RESULT
# =========================================

raw_text = search_response.text

print("\n=== RAW INTERNET RESULT ===\n")
print(raw_text)

# =========================================
# STEP 2:
# CONVERT TO JSON
# =========================================

json_prompt = f"""
Convert the following information into structured JSON.

Extract:
- topic
- summary
- important_points
- companies

Information:
{raw_text}
"""

print("\nConverting to structured JSON...\n")

json_response = client.models.generate_content(

    model="gemini-2.5-flash",

    contents=json_prompt,

    config={

        "response_mime_type": "application/json",

        "response_json_schema": SEARCH_SCHEMA,
    }
)

# =========================================
# CONVERT JSON STRING TO PYTHON DICT
# =========================================

result = json.loads(json_response.text)

# =========================================
# SAVE JSON
# =========================================

with open("output.json", "w", encoding="utf-8") as file:

    json.dump(
        result,
        file,
        indent=4
    )

# =========================================
# FINAL OUTPUT
# =========================================

print("\n=== STRUCTURED JSON ===\n")

print(
    json.dumps(
        result,
        indent=4
    )
)

print("\nSaved into output.json")