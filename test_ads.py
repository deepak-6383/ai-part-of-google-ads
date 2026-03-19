from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage("google-ads.yaml")

service = client.get_service("CustomerService")

accessible_customers = service.list_accessible_customers()

print("Accounts you can access:")
for resource_name in accessible_customers.resource_names:
    print(resource_name)