variable "aws_region" {
  description = "AWS region for deployment."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Resource name prefix."
  type        = string
  default     = "subjective-answer-evaluator"
}

variable "instance_type" {
  description = "EC2 instance type. Use a larger instance when enabling BERT."
  type        = string
  default     = "t3.medium"
}

variable "ssh_key_name" {
  description = "Existing EC2 key-pair name. Leave empty to disable SSH key association."
  type        = string
  default     = ""
}

variable "ssh_cidr" {
  description = "Trusted CIDR permitted to use SSH. Example: 203.0.113.10/32."
  type        = string
  default     = "127.0.0.1/32"
}

variable "repository_url" {
  description = "Public GitHub clone URL for this repository."
  type        = string
}

variable "repository_branch" {
  description = "Git branch to deploy."
  type        = string
  default     = "main"
}

variable "enable_bert" {
  description = "Enable sentence-transformer inference on EC2."
  type        = bool
  default     = true
}
