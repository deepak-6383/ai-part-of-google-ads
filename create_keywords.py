from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage()

customer_id = "2999904400"
ad_group_id = "193549238079"

service = client.get_service("AdGroupCriterionService")

keywords = ["buy shoes online", "best running shoes", "sports shoes"]

operations = []

for keyword in keywords:
    operation = client.get_type("AdGroupCriterionOperation")
    criterion = operation.create

    criterion.ad_group = f"customers/{customer_id}/adGroups/{ad_group_id}"
    criterion.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
    criterion.keyword.text = keyword
    criterion.keyword.match_type = client.enums.KeywordMatchTypeEnum.BROAD

    operations.append(operation)

response = service.mutate_ad_group_criteria(
    customer_id=customer_id,
    operations=operations
)

for result in response.results:
    print("Keyword added:", result.resource_name)