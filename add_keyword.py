from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage("google-ads.yaml")

customer_id = "2999904400"

service = client.get_service("AdGroupCriterionService")

operation = client.get_type("AdGroupCriterionOperation")
criterion = operation.create

criterion.ad_group = "customers/2999904400/adGroups/193549238079"
criterion.status = client.enums.AdGroupCriterionStatusEnum.ENABLED

criterion.keyword.text = "buy shoes online"
criterion.keyword.match_type = client.enums.KeywordMatchTypeEnum.BROAD

response = service.mutate_ad_group_criteria(
    customer_id=customer_id,
    operations=[operation],
)

print("Keyword added:", response.results[0].resource_name)