import json
from llm_service import call_llm
from prompt_template import build_prompt

def generate_ad_data(user_input):
    prompt = build_prompt(user_input)

    response = call_llm(prompt)

    # clean response (important for groq)
    start = response.find("{")
    end = response.rfind("}") + 1
    json_str = response[start:end]

    return json.loads(json_str)