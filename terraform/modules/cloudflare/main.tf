terraform {
  required_version = ">= 1.6.0"
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 4.45"
    }
  }
}

variable "zone_id" {
  type = string
}

variable "subdomain" {
  type    = string
  default = "api"
}

variable "target_alb_dns" {
  type = string
}

resource "cloudflare_record" "api_cname" {
  zone_id = var.zone_id
  name    = var.subdomain
  content = var.target_alb_dns
  type    = "CNAME"
  proxied = true
  ttl     = 1
  comment = "CareStack API ingress managed by Terraform"
}
