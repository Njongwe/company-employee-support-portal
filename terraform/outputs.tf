output "vpc_id" {
  description = "ID of the Employee Support Portal VPC"
  value       = aws_vpc.main.id
}

output "ec2_instance_id" {
  description = "ID of the Employee Support Portal EC2 instance"
  value       = aws_instance.portal.id
}

output "ec2_public_ip" {
  description = "Public IP address of the EC2 instance"
  value       = aws_instance.portal.public_ip
}

output "ec2_public_dns" {
  description = "Public DNS name of the EC2 instance"
  value       = aws_instance.portal.public_dns
}
