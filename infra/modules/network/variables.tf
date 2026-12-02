variable "name" {
  description = "Name tag prefix for every resource"
  type        = string
}

variable "vpc_cidr" {
  description = "The address range of the whole VPC, for example 10.0.0.0/16"
  type        = string

  validation {
    condition     = can(cidrhost(var.vpc_cidr, 0)) && endswith(var.vpc_cidr, "/16")
    error_message = "vpc_cidr must be a /16 range, for example 10.0.0.0/16."
  }
}

variable "subnets" {
  description = "One entry per subnet: its number inside the VPC, its AZ, and whether it is public"
  type = map(object({
    number = number
    az     = string
    public = bool
  }))
  default = {
    public-a  = { number = 1, az = "eu-central-1a", public = true }
    public-b  = { number = 2, az = "eu-central-1b", public = true }
    private-a = { number = 11, az = "eu-central-1a", public = false }
    private-b = { number = 12, az = "eu-central-1b", public = false }
  }
}
