from google.ads.googleads.client import GoogleAdsClient
from groq import Groq
import uuid
import json
import os

# -------- CONFIG --------
client = GoogleAdsClient.load_from_storage("google-ads.yaml")
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

customer_id = "2999904400"


# -------- AI FUNCTION --------
def generate_adgroup_with_ai(user_goal):
    prompt = f"""
    You are a Google Ads expert.

    User goal: "{user_goal}"

    Generate ONLY ONE AdGroup configuration.

    STRICT RULES:
    - Return ONLY JSON (no markdown)
    - Use only these values:
        type: SEARCH_STANDARD
        status: ENABLED or PAUSED
    - Always keep type as SEARCH_STANDARD
    - Keep status as PAUSED (safe)

    Output:
    {{
      "adgroup_name": "...",
      "type": "SEARCH_STANDARD",
      "status": "PAUSED",
      "bid": 20
    }}
    """

    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
    )

    content = response.choices[0].message.content.strip()

    # 🔥 Remove markdown if exists
    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()

    try:
        data = json.loads(content)

        # fallback safety
        if isinstance(data, list):
            data = data[0]

        return data

    except:
        print("❌ AI parsing failed")
        print(content)
        return None


# -------- CREATE ADGROUP --------
def create_ad_group(campaign_resource):

    ad_group_service = client.get_service("AdGroupService")
    operation = client.get_type("AdGroupOperation")
    ad_group = operation.create

    # 🔹 USER GOAL
    user_goal = input("\nEnter your business goal: ")

    # 🔹 AI GENERATION
    ai_data = generate_adgroup_with_ai(user_goal)

    if not ai_data:
        print("❌ AI failed")
        return

    print("\n🤖 AI AdGroup Config:", ai_data)

    # 🔹 EXTRACT VALUES
    adgroup_name = ai_data.get("adgroup_name", "AI AdGroup")
    status = ai_data.get("status", "PAUSED").upper()
    bid_inr = int(ai_data.get("bid", 20))

    # 🔹 VALIDATION
    if status not in ["ENABLED", "PAUSED"]:
        print("⚠️ Invalid status → defaulting to PAUSED")
        status = "PAUSED"

    # 🔹 Convert INR → micros
    bid = bid_inr * 1_000_000

    # 🔹 SET VALUES
    ad_group.name = f"{adgroup_name} {uuid.uuid4()}"
    ad_group.campaign = campaign_resource
    ad_group.type_ = client.enums.AdGroupTypeEnum.SEARCH_STANDARD
    ad_group.status = getattr(client.enums.AdGroupStatusEnum, status)
    ad_group.cpc_bid_micros = bid

    # 🔹 API CALL
    response = ad_group_service.mutate_ad_groups(
        customer_id=customer_id,
        operations=[operation],
    )

    resource_name = response.results[0].resource_name

    print("\n✅ AdGroup created:", resource_name)

    return resource_name


# -------- MAIN --------
if __name__ == "__main__":
    campaign_resource = "customers/2999904400/campaigns/23657361513"
    create_ad_group(campaign_resource)