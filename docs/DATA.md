# Data contract

profile.json: name, primary_category, phone, website, description, public_address are strings or null. business_model is storefront/service_area/hybrid. hours is a mapping supplied by owner; services and service_areas are arrays of strings; photo_count is a nonnegative integer or null. Service-area businesses must not expose a private address. Hours and other fields may require category-specific exceptions.

The score adds weights for present fields: name 10, category 15, phone 10, website 10, hours 10, description 10, services 10, photos 5, location 20. It checks presence only, not actual Google policy compliance. Missing and inapplicable fields require human assessment. Never compare different business models without context.

metrics.json: positive integer days_per_period, current and previous objects of nonnegative integer counts or null for website_clicks, call_clicks, direction_requests, qualified_enquiries. Operator must ensure equal comparable nonoverlapping periods and consistent metric definitions; code does not verify dates. Null means unavailable, not zero. Percent change is null when prior value is zero or missing.

Keep authorized input/output outside the repository; use data minimization, client-specific access control and provider-compliant retention. No customer identifiers required.
