terraform {
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.0"
    }
  }
}

variable "zone_id" {
  type = string
}

locals {
  records = jsondecode(file("${path.module}/../dist/records.json"))
}

resource "cloudflare_dns_record" "txt" {
  for_each = local.records

  zone_id = var.zone_id
  name    = each.key
  type    = "TXT"
  content = each.value
  ttl     = 60
}
