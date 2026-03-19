from google.ads.googleads.client import GoogleAdsClient
import uuid

client = GoogleAdsClient.load_from_storage("google-ads.yaml")

customer_id = "2999904400"

# -------- Get Enum Values --------
def get_enum_values(enum_class):
    return [name for name in enum_class.__dict__ if not name.startswith("_")]

# -------- Create Ad --------
def create_ad(ad_group_resource):

    service = client.get_service("AdGroupAdService")
    operation = client.get_type("AdGroupAdOperation")
    ad_group_ad = operation.create

    # 🔹 Set Ad Group
    ad_group_ad.ad_group = ad_group_resource
    ad = ad_group_ad.ad

    # 🔹 Final URL
    final_url = input("\nEnter Final URL (e.g., https://example.com): ").strip()
    ad.final_urls.append(final_url)

    rsa = ad.responsive_search_ad

    # 🔹 Headlines (FIXED ✅)
    print("\nEnter 3 Headlines (max 30 chars):")
    count = 0
    while count < 3:
        text = input(f"Headline {count+1}: ").strip()

        if len(text) < 3:
            print("❌ Too short. Try again.")
            continue

        if len(text) > 30:
            print("⚠ Too long → trimming...")
            text = text[:30]

        headline = client.get_type("AdTextAsset")
        headline.text = text
        rsa.headlines.append(headline)
        count += 1

    # 🔹 Descriptions (FIXED ✅)
    print("\nEnter 2 Descriptions (10–90 chars):")
    count = 0
    while count < 2:
        text = input(f"Description {count+1}: ").strip()

        if len(text) < 10:
            print("❌ Too short. Try again.")
            continue

        if len(text) > 90:
            print("⚠ Too long → trimming...")
            text = text[:90]

        desc = client.get_type("AdTextAsset")
        desc.text = text
        rsa.descriptions.append(desc)
        count += 1

    # 🔹 Status
    statuses = get_enum_values(client.enums.AdGroupAdStatusEnum)
    print("\nAvailable Ad Status:")
    for s in statuses:
        print(s)

    status = input("Enter Ad Status: ").upper()

    if status not in statuses:
        print("Invalid Status ❌")
        return

    ad_group_ad.status = getattr(client.enums.AdGroupAdStatusEnum, status)

    # 🔹 API Call
    response = service.mutate_ad_group_ads(
        customer_id=customer_id,
        operations=[operation],
    )

    resource_name = response.results[0].resource_name
    print("\n✅ Ad created:", resource_name)

    return resource_name


# -------- MAIN --------
if __name__ == "__main__":
    ad_group_resource = "customers/2999904400/adGroups/193549238079"
    create_ad(ad_group_resource)