import os
from dotenv import load_dotenv

load_dotenv()

META_APP_ID = os.environ["META_APP_ID"]
META_APP_SECRET = os.environ["META_APP_SECRET"]
REDIRECT_URI = os.environ.get("REDIRECT_URI", "http://localhost:5000/auth/callback")
GROQ_API_KEY = os.environ["GROQ_API_KEY"]
META_PAGE_ID = os.environ["META_PAGE_ID"]
IG_BUSINESS_ACCOUNT_ID = os.environ["IG_BUSINESS_ACCOUNT_ID"]
