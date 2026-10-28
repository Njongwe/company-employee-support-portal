variable "aws_region" {
  description = "AWS region where the infrastructure will be deployed"
  type        = string
  default     = "us-east-1"
}

variable "vpc_cidr" {
  description = "IP address range for the Employee Support Portal VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "IP address range for the public subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "availability_zone" {
  description = "Availability Zone for the public subnet"
  type        = string
  default     = "us-east-1a"
}

variable "http_port" {
  description = "HTTP port for the Employee Support Portal"
  type        = number
  default     = 80
}

variable "instance_type" {
  description = "EC2 instance type for the Employee Support Portal"
  type        = string
  default     = "t3.micro"
}

variable "instance_name" {
  description = "Name assigned to the Employee Support Portal EC2 instance"
  type        = string
  default     = "employee-support-portal-server"
}
