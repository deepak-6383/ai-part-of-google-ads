from google.ads.googleads.client import GoogleAdsClient
import uuid

client = GoogleAdsClient.load_from_storage("google-ads.yaml")
customer_id = "2999904400"

# -------- Get Enum List --------
def get_enum_values(enum_class):
    return [name for name in enum_class.__dict__ if not name.startswith("_")]

# -------- Create Ad Group --------
def create_ad_group(campaign_resource):

    ad_group_service = client.get_service("AdGroupService")
    operation = client.get_type("AdGroupOperation")
    ad_group = operation.create

    # 🔹 USER INPUT
    ad_group_name = input("\nEnter Ad Group Name: ")

    # 🔹 Show all types
    adgroup_types = get_enum_values(client.enums.AdGroupTypeEnum)
    print("\nAvailable Ad Group Types:")
    for t in adgroup_types:
        print(t)

    adgroup_type = input("Enter Ad Group Type: ").upper()

    if adgroup_type not in adgroup_types:
        print("Invalid Ad Group Type ❌")
        return

    # 🔹 Show all status
    statuses = get_enum_values(client.enums.AdGroupStatusEnum)
    print("\nAvailable Ad Group Status:")
    for s in statuses:
        print(s)

    status = input("Enter Ad Group Status: ").upper()

    if status not in statuses:
        print("Invalid Status ❌")
        return

    # 🔹 ✅ FIXED: Take INR instead of micros
    bid_inr = int(input("Enter CPC Bid (INR): "))
    bid = bid_inr * 1_000_000  # convert to micros

    # 🔹 ⚠️ IMPORTANT FIX (restrict type)
    if adgroup_type != "SEARCH_STANDARD":
        print("Only SEARCH_STANDARD allowed for SEARCH campaigns ❌")
        return

    # 🔹 Set values
    ad_group.name = f"{ad_group_name} {uuid.uuid4()}"
    ad_group.campaign = campaign_resource
    ad_group.type_ = getattr(client.enums.AdGroupTypeEnum, adgroup_type)
    ad_group.status = getattr(client.enums.AdGroupStatusEnum, status)
    ad_group.cpc_bid_micros = bid

    # 🔹 API Call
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