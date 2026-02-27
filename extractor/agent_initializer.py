import os
from openai import AzureOpenAI
from environment import OPENAI_API_KEY, OPENAI_AZURE_ENDPOINT


def initialize_openai_client():

    azure_endpoint = OPENAI_AZURE_ENDPOINT
    api_key = OPENAI_API_KEY
    client = AzureOpenAI(
        azure_endpoint=azure_endpoint,
        api_key=api_key,
        api_version="2024-02-01"
    )
    return client