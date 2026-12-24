variable "project_name" {
  type = string
}

variable "bucket_arn" {
  type = string
}

data "aws_iam_policy_document" "pod_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "carestack_app" {
  name               = "${var.project_name}-app-role"
  assume_role_policy = data.aws_iam_policy_document.pod_assume_role.json
}

data "aws_iam_policy_document" "least_priv_s3" {
  statement {
    sid     = "AllowIntakeDocReadWrite"
    actions = ["s3:GetObject", "s3:PutObject", "s3:ListBucket"]
    resources = [
      var.bucket_arn,
      "${var.bucket_arn}/*"
    ]
  }
}

resource "aws_iam_policy" "least_priv_s3" {
  name   = "${var.project_name}-s3-least-priv"
  policy = data.aws_iam_policy_document.least_priv_s3.json
}

resource "aws_iam_role_policy_attachment" "attach_s3" {
  role       = aws_iam_role.carestack_app.name
  policy_arn = aws_iam_policy.least_priv_s3.arn
}

output "app_role_arn" {
  value = aws_iam_role.carestack_app.arn
}
