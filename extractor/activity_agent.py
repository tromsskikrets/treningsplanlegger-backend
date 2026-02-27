from extractor.agent_initializer import initialize_openai_client

_client = None

def get_client():
    global _client
    if _client is None:
        _client = initialize_openai_client()
    return _client

def make_ai_request_streaming(prompt):
    response = get_client().chat.completions.create(
        model="gpt-4-2",
        messages=[
            {"role": "system", "content": "You are a helpful assistant fitering data and processing activities."},
            {"role": "user", "content": prompt}
        ],
        stream=True
    )
    return response
