def build_prompt(user_input):
    return f"""
    Generate Google Ads input values.

    Input:
    {user_input}

    Return ONLY JSON:

    {{
      "budget": number,
      "campaign_name": "",
      "adgroup_name": "",
      "headlines": ["", "", ""],
      "descriptions": ["", ""]
    }}
    """