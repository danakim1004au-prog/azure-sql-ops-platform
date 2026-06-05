resource "random_string" "suffix" {
  length  = 6
  lower   = true
  numeric = true
  special = false
  upper   = false
}

resource "random_password" "sql_admin" {
  length           = 24
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

resource "azurerm_resource_group" "main" {
  name     = var.resource_group_name
  location = var.location

  tags = local.tags
}

resource "azurerm_log_analytics_workspace" "main" {
  name                = "law-sql-ops-${random_string.suffix.result}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  sku                 = "PerGB2018"
  retention_in_days   = 30

  tags = local.tags
}

locals {
  name_suffix = random_string.suffix.result

  tags = {
    workload    = "azure-sql-ops-platform"
    environment = var.environment
    owner       = "cloud-ops"
    criticality = "high"
  }
}
