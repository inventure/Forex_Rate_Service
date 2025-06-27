tfstate_global_bucket        = "${get_aws_account_id()}-{{ .Env.COUNTRY }}-{{ .Env.ENVIRONMENT }}-terraform-state"
tfstate_global_bucket_region = "{{ .Env.REGION }}"
aws_profile                  = "atlas-{{ .Env.COUNTRY }}-{{ .Env.ENVIRONMENT }}"
