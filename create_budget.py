from google.ads.googleads.client import GoogleAdsClient
import uuid

def create_budget(client, customer_id, budget_amount):

    budget_service = client.get_service("CampaignBudgetService")

    budget_operation = client.get_type("CampaignBudgetOperation")
    budget = budget_operation.create

    budget.name = f"AI Budget {uuid.uuid4()}"
    budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    budget.amount_micros = int(budget_amount) * 1_000_000

    response = budget_service.mutate_campaign_budgets(
        customer_id="2999904400",
        operations=[budget_operation],
    )

    resource_name = response.results[0].resource_name

    print("✅ Budget created:", resource_name)

    return resource_name