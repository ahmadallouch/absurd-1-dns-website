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

resource "cloudflare_dns_record" "txt" {
  for_each = jsondecode(file("${path.module}/../dist/records.json"))

  zone_id = var.zone_id
  name    = each.key
  type    = "TXT"
  ttl     = 60
  content = join(" ", [for i in range(0, length(each.value), 255) : "\"${substr(each.value, i, 255)}\""])
}
