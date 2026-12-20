variable "aws_region" {
  description = "AWS region for the entire stack. CloudFront and WAF are not deployed."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Lowercase project prefix used in resource names."
  type        = string
  default     = "nova-store"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,18}$", var.project_name))
    error_message = "project_name must be 3-19 lowercase letters, numbers, or hyphens and start with a letter."
  }
}

variable "cognito_domain_prefix" {
  description = "Globally unique Cognito hosted UI domain prefix."
  type        = string
}

variable "log_retention_days" {
  type    = number
  default = 7
}
