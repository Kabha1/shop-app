output "vpc_id" {
  description = "The VPC ID"
  value       = aws_vpc.main.id
}

output "public_subnets" {
  description = "Public subnets: name => subnet ID. The names are known before apply."
  value       = { for name, s in var.subnets : name => aws_subnet.this[name].id if s.public }
}

output "private_subnets" {
  description = "Private subnets: name => subnet ID"
  value       = { for name, s in var.subnets : name => aws_subnet.this[name].id if !s.public }
}
