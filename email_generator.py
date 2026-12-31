#email_generator.py
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma3:4b"

#Generate email content using a locally running Ollama model.
def generate_email(prompt):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": (
                    "You are MailPilot AI, a professional email assistant. "
                    "Generate clear, natural, contextually appropriate emails. "
                    "Do not invent facts or commitments. "
                    "Return only the email content.\n\n"
                    f"{prompt}"
                ),
                "stream": False,
                "options": {
                    "temperature": 0.4,
                    "num_predict": 500
                }
            },
            timeout=180
        )

        response.raise_for_status()

        result = response.json()
        email = result.get("response", "").strip()

        if not email:
            return "Error: The model returned an empty response."

        return email

    except requests.exceptions.ConnectionError:
        return (
            "Error: Cannot connect to Ollama. "
            "Please ensure Ollama is running."
        )

    except requests.exceptions.Timeout:
        return "Error: Email generation timed out. Please try again."

    except requests.exceptions.RequestException as e:
        return f"Error communicating with Ollama: {e}"

    except Exception as e:
        return f"Unexpected error: {e}"