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
  # TXT strings max out at 255 chars, so send long values as several quoted strings
  content = join(" ", [for i in range(0, length(each.value), 255) : "\"${substr(each.value, i, 255)}\""])
  comment = "absurd-dns"
  ttl     = 60
}
