from google.ads.googleads.client import GoogleAdsClient
from groq import Groq
import json
import os
import re

# -------- CONFIG --------
client = GoogleAdsClient.load_from_storage("google-ads.yaml")
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

customer_id = "2999904400"

# -------- UTIL FUNCTION --------
def extract_json(text):
    """
    Safely extract JSON object from a string.
    Handles extra text or markdown from AI output.
    """
    # Remove Markdown code blocks
    text = text.strip()
    if text.startswith("```"):
        text = text.replace("```json", "").replace("```", "").strip()
    
    # Find first {...} block
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in AI output")
    
    return match.group()

# -------- AI FUNCTION --------
def generate_ad_with_ai(user_goal):
    prompt = f"""
You are a Google Ads expert.

User goal: "{user_goal}"

Generate a Responsive Search Ad.

STRICT RULES:
- Return ONLY JSON
- DO NOT add explanation
- DO NOT add extra text before or after JSON
- Headlines: 3 (max 30 chars)
- Descriptions: 2 (10–90 chars)

Output:
{{
  "final_url": "https://example.com",
  "headlines": ["...", "...", "..."],
  "descriptions": ["...", "..."]
}}
"""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
        )

        content = response.choices[0].message.content.strip()
        content_json_str = extract_json(content)
        data = json.loads(content_json_str)

        # fallback if list
        if isinstance(data, list):
            data = data[0]

        return data

    except Exception as e:
        print("❌ AI parsing failed:", e)
        print("Raw AI output:", content)
        return None

# -------- CREATE AD --------
def create_ad(ad_group_resource):

    service = client.get_service("AdGroupAdService")
    operation = client.get_type("AdGroupAdOperation")
    ad_group_ad = operation.create

    ad_group_ad.ad_group = ad_group_resource
    ad = ad_group_ad.ad

    # 🔹 USER GOAL
    user_goal = input("\nEnter your business goal: ")

    # 🔹 AI GENERATION
    ai_data = generate_ad_with_ai(user_goal)

    if not ai_data:
        print("❌ AI failed to generate ad data")
        return

    print("\n🤖 AI Ad Config:", ai_data)

    # 🔹 Final URL
    final_url = ai_data.get("final_url", "https://example.com")
    ad.final_urls.append(final_url)

    rsa = ad.responsive_search_ad

    # 🔹 Headlines (VALIDATION)
    headlines = ai_data.get("headlines", [])[:3]
    for text in headlines:
        text = text.strip()
        if len(text) > 30:
            text = text[:30]

        headline = client.get_type("AdTextAsset")
        headline.text = text
        rsa.headlines.append(headline)

    # 🔹 Descriptions (VALIDATION)
    descriptions = ai_data.get("descriptions", [])[:2]
    for text in descriptions:
        text = text.strip()
        if len(text) < 10:
            continue
        if len(text) > 90:
            text = text[:90]

        desc = client.get_type("AdTextAsset")
        desc.text = text
        rsa.descriptions.append(desc)

    # 🔹 Status (SAFE DEFAULT)
    ad_group_ad.status = client.enums.AdGroupAdStatusEnum.PAUSED

    # 🔹 API CALL
    try:
        response = service.mutate_ad_group_ads(
            customer_id=customer_id,
            operations=[operation],
        )
        resource_name = response.results[0].resource_name
        print("\n✅ Ad created:", resource_name)
        return resource_name

    except Exception as e:
        print("❌ Ad creation failed:", e)
        return None

# -------- MAIN --------
if __name__ == "__main__":
    ad_group_resource = "customers/2999904400/adGroups/193549238079"
    create_ad(ad_group_resource)