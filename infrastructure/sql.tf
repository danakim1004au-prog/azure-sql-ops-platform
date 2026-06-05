resource "azurerm_mssql_server" "main" {
  name                         = "sql-sqlops-${local.name_suffix}"
  resource_group_name          = azurerm_resource_group.main.name
  location                     = azurerm_resource_group.main.location
  version                      = "12.0"
  administrator_login          = var.sql_admin_login
  administrator_login_password = random_password.sql_admin.result
  minimum_tls_version          = "1.2"

  azuread_administrator {
    login_username              = var.sql_entra_admin_login
    object_id                   = data.azurerm_client_config.current.object_id
    azuread_authentication_only = true
  }

  identity {
    type = "SystemAssigned"
  }

  tags = local.tags
}

resource "azurerm_mssql_database" "main" {
  name           = "sqldb-operations"
  server_id      = azurerm_mssql_server.main.id
  sku_name       = var.sql_sku_name
  max_size_gb    = 5
  zone_redundant = false

  short_term_retention_policy {
    retention_days = 7
  }

  long_term_retention_policy {
    weekly_retention  = "P4W"
    monthly_retention = "P12M"
    week_of_year      = 1
  }

  tags = local.tags
}

resource "azurerm_monitor_diagnostic_setting" "sql_database" {
  name                       = "diag-sqldb-operations"
  target_resource_id         = azurerm_mssql_database.main.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "SQLInsights"
  }

  enabled_log {
    category = "AutomaticTuning"
  }

  metric {
    category = "Basic"
    enabled  = true
  }
}
