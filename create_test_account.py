from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage("google-ads.yaml")

customer_service = client.get_service("CustomerService")

customer = client.get_type("Customer")
customer.descriptive_name = "API Test Client"
customer.currency_code = "USD"
customer.time_zone = "America/New_York"

response = customer_service.create_customer_client(
    customer_id="2999904400",
    customer_client=customer
)

print(response.resource_name)