
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://rekhdevirishi5-design.github.io",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"]
)
import os
import requests

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Rishi AI")

# Website allowed to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://YOUR-GITHUB-USERNAME.github.io",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {
        "message": "Rishi AI is online!"
    }

@app.get("/ask")
def ask(question: str):

    question = question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is not configured."
        )

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.8-flash"
    )

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{model}:generateContent"
    )

    try:
        response = requests.post(
            url,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "contents": [{
                    "parts": [{
                        "text": question
                    }]
                }]
            },
            timeout=25
        )

        response.raise_for_status()
        result = response.json()

        candidates = result.get("candidates", [])

        if not candidates:
            raise HTTPException(
                status_code=502,
                detail="Gemini did not return an answer."
            )

        parts = candidates[0].get(
            "content", {}
        ).get("parts", [])

        answer = "".join(
            part.get("text", "")
            for part in parts
        )

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="The AI returned an empty answer."
            )

        return {
            "question": question,
            "answer": answer
        }

    except requests.HTTPError as error:
        status = error.response.status_code

        if status == 503:
            message = "Gemini is temporarily busy. Please try again later."
        elif status == 429:
            message = "Gemini usage limit reached. Please try again later."
        elif status in (400, 403, 404):
            message = "Please check the Gemini model and API configuration."
        else:
            message = f"Gemini API returned error {status}."

        raise HTTPException(
            status_code=502,
            detail=message
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to Gemini."
        )
