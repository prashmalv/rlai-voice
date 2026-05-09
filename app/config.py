import os

class Config:
    # Twilio configuration
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

    # AI configuration
    AI_API_KEY = os.getenv("AI_API_KEY")
    AI_MODEL = os.getenv("AI_MODEL")

    # Environment settings
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")  # default to development

    @staticmethod
    def validate():
        required_keys = [
            "TWILIO_ACCOUNT_SID",
            "TWILIO_AUTH_TOKEN",
            "TWILIO_PHONE_NUMBER",
            "AI_API_KEY",
            "AI_MODEL"
        ]
        for key in required_keys:
            if not os.getenv(key):
                raise ValueError(f"Missing required environment variable: {key}")