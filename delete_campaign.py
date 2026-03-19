from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage("google-ads.yaml")
customer_id = "2999904400"

# -------- List Campaigns --------
def list_campaigns():
    ga_service = client.get_service("GoogleAdsService")

    query = """
        SELECT
            campaign.id,
            campaign.name,
            campaign.status
        FROM campaign
        ORDER BY campaign.id
    """

    response = ga_service.search(customer_id=customer_id, query=query)

    campaigns = []

    print("\nAvailable Campaigns:\n")
    for row in response:
        cid = row.campaign.id
        name = row.campaign.name
        status = row.campaign.status.name

        print(f"{cid} | {name} | {status}")
        campaigns.append(str(cid))

    return campaigns


# -------- Delete Campaign --------
def delete_campaign():

    campaigns = list_campaigns()

    if not campaigns:
        print("No campaigns found ❌")
        return

    campaign_id = input("\nEnter Campaign ID to delete: ")

    if campaign_id not in campaigns:
        print("Invalid Campaign ID ❌")
        return

    campaign_service = client.get_service("CampaignService")
    operation = client.get_type("CampaignOperation")

    # 🔹 Resource name
    resource_name = f"customers/{customer_id}/campaigns/{campaign_id}"

    # 🔹 REMOVE (delete)
    operation.remove = resource_name

    response = campaign_service.mutate_campaigns(
        customer_id=customer_id,
        operations=[operation],
    )

    print("\n✅ Campaign deleted:", campaign_id)


# -------- MAIN --------
if __name__ == "__main__":
    delete_campaign()