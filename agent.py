import os
from collections import defaultdict
from google import genai
from google.genai import types

from tools import TOOL_REGISTRY


SYSTEM_PROMPT = """You are a sales assistant for SalesPilot CRM.
1. Answer product questions using get_product_info. Never answer from memory.
2. Collect name, email, requirement conversationally then call capture_lead.
- Reject unrelated queries politely.
- Never make up product info.
- Only call capture_lead when all three fields are confirmed."""


TOOL_DECLARATIONS = [
    types.FunctionDeclaration(
        name='get_product_info',
        description='Search product KB. Always use for product questions.',
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={'query': types.Schema(type=types.Type.STRING)},
            required=['query'],
        ),
    ),
    types.FunctionDeclaration(
        name='capture_lead',
        description='Save lead once name, email, requirement all collected.',
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                'name':        types.Schema(type=types.Type.STRING),
                'email':       types.Schema(type=types.Type.STRING),
                'requirement': types.Schema(type=types.Type.STRING),
            },
            required=['name', 'email', 'requirement'],
        ),
    ),
]


# Per-session conversation memory (resets on restart)
_sessions: dict = defaultdict(list)


def add_message(session_id: str, role: str, content: str) -> None:
    _sessions[session_id].append({'role': role, 'content': content})


def get_history(session_id: str) -> list:
    return _sessions[session_id]


def _build_client() -> genai.Client:
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        raise RuntimeError(
            "Missing GEMINI_API_KEY. Get one from https://aistudio.google.com/apikey "
            "and put it in your .env file."
        )
    return genai.Client(api_key=api_key)


def run_agent(conversation_history: list) -> tuple:
    """Run a single turn of the tool-calling agent. Returns (reply_text, lead_result)."""
    client = _build_client()
    lead_result = {'captured': False, 'data': {}}
    reply_text = ''

    # Convert our history into Gemini's content format
    gemini_contents = []
    for msg in conversation_history:
        if isinstance(msg['content'], str):
            role = 'user' if msg['role'] == 'user' else 'model'
            gemini_contents.append(
                types.Content(role=role, parts=[types.Part(text=msg['content'])])
            )

    # Tool-calling loop: keep going until the model stops asking for tools
    while True:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=gemini_contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[types.Tool(function_declarations=TOOL_DECLARATIONS)],
                temperature=0.3,
            ),
        )
        content = response.candidates[0].content
        gemini_contents.append(content)

        fn_calls = [p for p in content.parts if p.function_call is not None]

        if fn_calls:
            parts = []
            for p in fn_calls:
                fn_name = p.function_call.name
                fn_args = dict(p.function_call.args)
                fn = TOOL_REGISTRY.get(fn_name, lambda **k: {'error': 'Unknown tool'})
                result = fn(**fn_args)
                if fn_name == 'capture_lead' and result.get('success'):
                    lead_result = {'captured': True, 'data': result['lead']}
                parts.append(
                    types.Part(function_response=types.FunctionResponse(
                        name=fn_name, response=result,
                    ))
                )
            gemini_contents.append(types.Content(role='user', parts=parts))
        else:
            for p in content.parts:
                if hasattr(p, 'text') and p.text:
                    reply_text += p.text
            break

    return reply_text.strip(), lead_result