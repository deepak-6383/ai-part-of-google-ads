from google.ads.googleads.client import GoogleAdsClient
import uuid

client = GoogleAdsClient.load_from_storage("google-ads.yaml")

customer_id = "2999904400"

budget_service = client.get_service("CampaignBudgetService")

# -------- Get Enum Values --------
def get_enum_values(enum_class):
    return [name for name in enum_class.__dict__ if not name.startswith("_")]

# -------- Show Delivery Methods --------
delivery_methods = get_enum_values(client.enums.BudgetDeliveryMethodEnum)

print("\nAvailable Delivery Methods:")
for method in delivery_methods:
    print(method)

# -------- User Input --------
user_method = input("\nEnter Delivery Method: ").upper()

if user_method not in delivery_methods:
    print("Invalid Delivery Method ❌")
    exit()

# -------- Budget Creation --------
budget_operation = client.get_type("CampaignBudgetOperation")
budget = budget_operation.create

budget.name = f"Test Budget {uuid.uuid4()}"

budget.delivery_method = getattr(
    client.enums.BudgetDeliveryMethodEnum,
    user_method
)

# 🔹 Budget Amount Input
amount = int(input("Enter Budget Amount (in INR): "))

# Convert to micros (1 INR = 1,000,000 micros)
budget.amount_micros = amount * 1_000_000

# -------- API Call --------
response = budget_service.mutate_campaign_budgets(
    customer_id=customer_id,
    operations=[budget_operation],
)

print("\n✅ Budget created:", response.results[0].resource_name)