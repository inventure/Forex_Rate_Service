# Terragrunt is a thin wrapper for Terraform that provides extra tools for working with multiple Terraform modules,
# remote state, and locking: https://github.com/gruntwork-io/terragrunt
remote_state {
  backend = "s3"
  config = {
    encrypt = true
    bucket  = "tala-{{ .Env.COUNTRY }}-{{ .Env.ENVIRONMENT }}-terraform-state"
    key     = "<app-name>/${path_relative_to_include()}/terraform.tfstate"
    region  = "{{ .Env.REGION }}"
  }
}
terraform {
  extra_arguments "bucket" {
    commands = "${get_terraform_commands_that_need_vars()}"
  }
}
