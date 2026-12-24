variable "project_name" {
  type = string
}

variable "bucket_name" {
  type = string
}

resource "aws_s3_bucket" "intake_docs" {
  bucket        = var.bucket_name
  force_destroy = true

  tags = {
    Name    = "${var.project_name}-intake-docs"
    Project = var.project_name
    HIPAA   = "aligned-synthetic"
  }
}

resource "aws_s3_bucket_versioning" "intake_docs" {
  bucket = aws_s3_bucket.intake_docs.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "intake_docs" {
  bucket = aws_s3_bucket.intake_docs.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "intake_docs" {
  bucket                  = aws_s3_bucket.intake_docs.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

output "bucket_arn" {
  value = aws_s3_bucket.intake_docs.arn
}

output "bucket_id" {
  value = aws_s3_bucket.intake_docs.id
}
