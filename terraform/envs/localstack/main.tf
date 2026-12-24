terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.75"
    }
  }
}

provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    s3  = "http://localhost:4566"
    iam = "http://localhost:4566"
    ec2 = "http://localhost:4566"
    sts = "http://localhost:4566"
  }
}

module "vpc" {
  source       = "../../modules/vpc"
  project_name = "carestack-local"
}

module "storage" {
  source       = "../../modules/storage"
  project_name = "carestack-local"
  bucket_name  = "carestack-local-intake-docs"
}

module "iam" {
  source       = "../../modules/iam"
  project_name = "carestack-local"
  bucket_arn   = module.storage.bucket_arn
}

output "vpc_id" {
  value = module.vpc.vpc_id
}

output "s3_bucket_id" {
  value = module.storage.bucket_id
}

output "app_role_arn" {
  value = module.iam.app_role_arn
}
