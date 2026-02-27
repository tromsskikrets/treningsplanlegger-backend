import os

DB_HOST = os.environ['DB_HOST']
DB_PORT = os.environ['DB_INTERNAL_PORT']
DB_PASSWORD = os.environ['DB_PASSWORD']

OPENAI_API_KEY = os.environ['OPENAI_API_KEY']
OPENAI_ASSISTANT_ID = os.environ['OPENAI_ASSISTANT_ID']
OPENAI_AZURE_ENDPOINT = os.environ['OPENAI_AZURE_ENDPOINT']

SYSTEM_PROMPT_PATH = os.environ["SYSTEM_PROMPT_PATH"]

TEST = os.environ.get('TEST') == "True"

OIDC_ISSUER = os.environ['OIDC_ISSUER']
OIDC_CLIENT_ID = os.environ['OIDC_CLIENT_ID']
OIDC_REDIRECT_URL = os.environ['OIDC_REDIRECT_URL']

SESSION_TTL = int(os.environ.get("SESSION_TTL_MINUTES", 60))
ENVIRONMENT = os.environ.get("ENVIRONMENT", "production")



