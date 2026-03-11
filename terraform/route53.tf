locals {
  enable_custom_domain   = var.route53_zone_id != "" && var.api_subdomain != ""
  enable_cloudfront_fqdn = local.enable_custom_domain
  api_subdomain_with_env = var.environment == "production" || endswith(lower(var.api_subdomain), lower(var.environment)) ? var.api_subdomain : "${var.api_subdomain}-${var.environment}"
}

data "aws_route53_zone" "api" {
  count   = var.route53_zone_id != "" ? 1 : 0
  zone_id = var.route53_zone_id
}

locals {
  api_fqdn = var.route53_zone_id != "" && var.api_subdomain != "" ? "${local.api_subdomain_with_env}.${trim(data.aws_route53_zone.api[0].name, ".")}" : ""
}

resource "aws_route53_record" "api_cloudfront" {
  count   = local.enable_cloudfront_fqdn ? 1 : 0
  zone_id = var.route53_zone_id
  name    = local.api_fqdn
  type    = "A"

  alias {
    name                   = aws_cloudfront_distribution.api.domain_name
    zone_id                = aws_cloudfront_distribution.api.hosted_zone_id
    evaluate_target_health = false
  }
}
