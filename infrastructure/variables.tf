variable "location" {
  description = "Azure region for all resources."
  type        = string
  default     = "canadacentral"
}

variable "resource_group_name" {
  description = "Resource group name."
  type        = string
  default     = "rg-azure-sql-ops-platform"
}

variable "environment" {
  description = "Environment tag."
  type        = string
  default     = "portfolio"
}

variable "sql_admin_login" {
  description = "SQL administrator login for initial provisioning."
  type        = string
  default     = "sqlopsadmin"
}

variable "alert_email" {
  description = "Operations email for Azure Monitor action group notifications."
  type        = string
  default     = "ops@example.com"
}

variable "sql_entra_admin_login" {
  description = "Microsoft Entra login name to configure as Azure SQL administrator."
  type        = string
  default     = "admin@example.com"
}

variable "sql_sku_name" {
  description = "Azure SQL database SKU. S0 is broadly supported for the demo."
  type        = string
  default     = "S0"
}
