from ai_orchestrator import generate_ad_data
from create_campaign import create_campaign
from create_adgroup import create_ad_group
from create_ad import create_ad
from create_budget import create_budget

from google.ads.googleads.client import GoogleAdsClient

# load client
client = GoogleAdsClient.load_from_storage("google-ads.yaml")

customer_id = "6985953531"

# 🔥 Step 1: Get AI data
data = generate_ad_data("online shoes store india")

print("AI DATA:", data)

# 🔥 Step 2: Create Budget
budget_id = create_budget(client, customer_id, data["budget"])

# 🔥 Step 3: Create Campaign
campaign_id = create_campaign(
    client,
    customer_id,
    data["campaign_name"],
    budget_id
)

# 🔥 Step 4: Create AdGroup
adgroup_id = create_ad_group(
    client,
    customer_id,
    campaign_id,
    data["adgroup_name"]
)

# 🔥 Step 5: Create Ad
create_ad(
    client,
    customer_id,
    adgroup_id,
    data["headlines"],
    data["descriptions"]
)

print("✅ ALL DONE")