#intelligence/email_classifier.py

import json
import requests
from typing import Any

# Ollama configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma3:4b"


class EmailClassifier:
    #Classifies emails using a locally running Ollama model.

    def __init__(self):
        self.url = OLLAMA_URL
        self.model = MODEL_NAME

    
    def _build_prompt(self, subject: str, email_body: str) -> str:
        return f"""
You are MailPilot AI. Analyze the email and classify it.

SUBJECT: {subject}
BODY: {email_body}

Return these fields:
- category: Work, Personal, Finance, Promotion, Social, or Other.
- priority: High, Medium, or Low.
- requires_reply: true or false.
- important_dates: Explicitly mentioned dates or deadlines only.
- suggested_action: One short, practical next step.

Classification guidelines:
- Work: Professional/business communication.
- Personal: Direct messages between people, including invitations.
- Finance: Bills, payments, banking, and transactions.
- Promotion: Marketing, advertisements, offers, and newsletters.
- Social: Automated social-network notifications and activity.
- Other: Anything else.

Priority:
- High: Immediate deadlines or genuinely urgent issues.
- Medium: Requires attention but can wait.
- Low: Informational, promotional, or optional.

Set requires_reply to true only when a direct response is reasonably
expected. A social media notification or promotional email normally
does not require a reply.

Do not invent facts, dates, or actions. Base decisions only on the email.
Return valid JSON only, with no Markdown or explanations.

JSON format:
{{
    "category": "Personal",
    "priority": "Medium",
    "requires_reply": true,
    "important_dates": ["Saturday"],
    "suggested_action": "Respond to the invitation."
}}
"""

    def _determine_priority(self, classification, subject, email_body):
        category = classification["category"]

        # Promotional emails should remain low priority.
        if category == "Promotion":
            return "Low"

        email_text = f"{subject} {email_body}".lower()

        # Informational emails should not become urgent
        # just because their subject contains "urgent".
        informational_phrases = [
            "no action required",
            "no response required",
            "no action or response is required",
            "for your information",
            "informational update"
        ]

        if any(phrase in email_text for phrase in informational_phrases):
            return "Low"

        urgent_keywords = [
            "urgent",
            "immediately",
            "asap",
            "within 24 hours",
            "by tomorrow",
            "overdue",
            "past due",
            "account suspended",
            "service interruption"
        ]

        if any(keyword in email_text for keyword in urgent_keywords):
            return "High"

        if classification["requires_reply"]:
            return "Medium"

        if classification["important_dates"]:
            return "Medium"

        return "Low"

    def _determine_requires_reply(self, classification, subject, email_body):
        category = classification["category"]

        email_text = f"{subject} {email_body}".lower()

        # Financial payment instructions do not automatically
        # mean that an email reply is required.
        reply_indicators = [
            "please reply",
            "please respond",
            "let us know",
            "please confirm",
            "confirm with us",
            "contact us",
            "get back to us",
            "please call us"
        ]

        if category == "Finance":
            return any(
                phrase in email_text
                for phrase in reply_indicators
            )

        return classification["requires_reply"]

    def classify_email(self, subject: str, email_body: str) -> dict[str, Any]:
        """
        Classify an email and return structured JSON.
        """

        if not subject.strip() and not email_body.strip():
            return {"error": "Email subject and body cannot both be empty."}

        prompt = self._build_prompt(subject, email_body)

        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 300
                    }
                },
                timeout=180
            )

            response.raise_for_status()

            result = response.json()
            raw_output = result.get("response", "").strip()

            if not raw_output:
                return {"error": "The model returned an empty response."}

            classification = json.loads(raw_output)

            # Validate the response structure.
            required_fields = {
                "category",
                "priority",
                "requires_reply",
                "important_dates",
                "suggested_action"
            }

            if not required_fields.issubset(classification.keys()):
                return {"error": "Model response is missing required fields."}

            valid_categories = {
                "Work", "Personal", "Finance",
                "Promotion", "Social", "Other"
            }

            valid_priorities = {"High", "Medium", "Low"}

            if classification["category"] not in valid_categories:
                return {"error": "Invalid email category returned by model."}

            if classification["priority"] not in valid_priorities:
                return {"error": "Invalid priority returned by model."}

            if not isinstance(classification["requires_reply"], bool):
                return {"error": "Invalid requires_reply value."}

            if not isinstance(classification["important_dates"], list):
                return {"error": "Invalid important_dates value."}

            if not all(
                isinstance(date, str)
                for date in classification["important_dates"] ):
                return {"error": "Important dates must contain strings."}

            if not isinstance(classification["suggested_action"], str):
                return {"error": "Invalid suggested_action value."}

            classification["priority"] = self._determine_priority(classification, subject, email_body)
            classification["requires_reply"] = self._determine_requires_reply(classification, subject, email_body)

            return classification

        except requests.exceptions.ConnectionError:
            return {"error": "Cannot connect to Ollama. Make sure Ollama is running."}

        except requests.exceptions.Timeout:
            return {"error": "Email classification timed out. Please try again."}

        except requests.exceptions.RequestException as e:
            return {"error": f"Ollama communication error: {str(e)}"}

        except json.JSONDecodeError:
            return {"error": "The model returned invalid JSON."}

        except Exception as e:
            return {"error": f"Unexpected error: {str(e)}"}
