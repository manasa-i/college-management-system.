 
import os
import json
import urllib.request
import urllib.error
from pathlib import Path

from rag.retriever import build_retriever, search_documents


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"


# ==========================================
# 2. LOAD GEMINI API KEY
# ==========================================

if ENV_PATH.exists():

    with open(ENV_PATH, "r", encoding="utf-8") as file:

        for line in file:

            name, separator, value = line.strip().partition("=")

            if separator and name.strip() == "GEMINI_API_KEY":

                os.environ["GEMINI_API_KEY"] = (
                    value.strip().strip('"').strip("'")
                )


API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:

    raise ValueError(
        "Gemini API key not found. Please check your .env file."
    )


# ==========================================
# 3. BUILD CMS KNOWLEDGE BASE
# ==========================================

print("\nPreparing CMS knowledge base...")

chunks, chunk_vectors = build_retriever()


# ==========================================
# 4. GENERATE AI ANSWERS
# ==========================================

def generate_answer(question):

    question = question.strip()

    if not question:

        return "Please enter a question."


    # Retrieve the six most relevant document sections

    try:

        results = search_documents(
            question,
            chunks,
            chunk_vectors,
            top_k=6
        )

    except Exception as error:

        return f"Document retrieval error: {error}"


    if not results:

        return (
            "Sorry, this information is not available "
            "in the CMS knowledge base."
        )


    # Prepare retrieved information

    context = "\n\n".join(
        result["text"] for result in results
    )


    # ==========================================
    # 5. STRICT AI INSTRUCTIONS
    # ==========================================

    prompt = f"""
You are the CMS College AI Information Assistant.

Your responsibility is to answer student questions
using the CMS information provided below.

FOLLOW THESE RULES CAREFULLY:

1. Use only facts explicitly available in the
   provided CMS information.

2. Understand the meaning and intention of the
   student's question. Do not require exact wording.

3. If the student asks about courses, branches,
   departments or programmes, search the provided
   information for the relevant details.

4. If a branch is explicitly mentioned in the
   provided information, include it in your answer.

5. Do not confuse departments, degree programmes
   and individual subjects.

6. Do not invent additional branches, courses,
   subjects, facilities, fees or other details.

7. Do not use your general knowledge to fill
   missing information.

8. You may combine relevant facts from different
   provided sections to give a complete answer.

9. Do not say information is unavailable if the
   answer is actually present in the provided text.

10. If the requested information genuinely does
    not appear in the provided text, clearly say so.

11. Give direct, relevant and complete answers.

12. Use simple English that students can understand.

13. Do not mention irrelevant information.

COLLEGE INFORMATION:

{context}

STUDENT QUESTION:

{question}

Now answer the student's question using only
the information provided above.
"""


    # ==========================================
    # 6. CONNECT TO GEMINI API
    # ==========================================

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/gemini-3.5-flash-lite:generateContent"
    )


    data = {

        "contents": [

            {
                "parts": [

                    {
                        "text": prompt
                    }

                ]
            }

        ],

        "generationConfig": {

            "temperature": 0

        }

    }


    request_data = json.dumps(data).encode("utf-8")


    request = urllib.request.Request(

        url,

        data=request_data,

        headers={

            "Content-Type": "application/json",

            "x-goog-api-key": API_KEY

        },

        method="POST"

    )


    # ==========================================
    # 7. GET AI RESPONSE
    # ==========================================

    try:

        with urllib.request.urlopen(
            request,
            timeout=60
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )


        return (
            result["candidates"][0]
            ["content"]["parts"][0]["text"]
        )


    except urllib.error.HTTPError as error:

        details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        return f"Gemini API error ({error.code}): {details}"


    except urllib.error.URLError as error:

        return f"Connection error: {error.reason}"


    except (KeyError, IndexError, ValueError) as error:

        return f"Could not read Gemini response: {error}"


# ==========================================
# 8. TEST CHATBOT IN TERMINAL
# ==========================================

if __name__ == "__main__":

    print("\n====================================")
    print("      CMS AI COLLEGE ASSISTANT")
    print("====================================")

    while True:

        question = input(
            "\nAsk a question (type exit to stop): "
        )

        if question.lower().strip() == "exit":

            print("Thank you for using CMS AI Assistant!")

            break


        if not question.strip():

            print("Please enter a question.")

            continue


        print("\nGenerating answer...")

        answer = generate_answer(question)

        print("\nAI ANSWER:\n")

        print(answer)
