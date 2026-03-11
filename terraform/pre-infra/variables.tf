variable "aws_region" {
  type        = string
  default     = "us-west-1"
  description = "AWS region for the state bucket and lock table."
}

variable "state_bucket_name" {
  type        = string
  default     = "ehs-ai-agent-terraform-deploy"
  description = "Name of the S3 bucket for Terraform state (must be globally unique)."
}

variable "enable_lock_table" {
  type        = bool
  default     = true
  description = "Create DynamoDB table for state locking."
}

variable "lock_table_name" {
  type        = string
  default     = "terraform-state-locks"
  description = "Name of the DynamoDB table for state locking."
}
