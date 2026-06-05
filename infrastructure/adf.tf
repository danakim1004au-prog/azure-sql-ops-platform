resource "azurerm_data_factory" "main" {
  name                = "adf-sql-ops-${local.name_suffix}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name

  identity {
    type = "SystemAssigned"
  }

  tags = local.tags
}

resource "azurerm_data_factory_pipeline" "daily_sql_load" {
  name            = "daily-sql-load"
  data_factory_id = azurerm_data_factory.main.id

  activities_json = jsonencode([
    {
      name = "ValidateSource"
      type = "Wait"
      typeProperties = {
        waitTimeInSeconds = 5
      }
    },
    {
      name = "LoadSqlOperations"
      type = "Wait"
      dependsOn = [
        {
          activity             = "ValidateSource"
          dependencyConditions = ["Succeeded"]
        }
      ]
      typeProperties = {
        waitTimeInSeconds = 5
      }
    }
  ])
}

resource "azurerm_monitor_diagnostic_setting" "adf" {
  name                       = "diag-adf-sql-ops"
  target_resource_id         = azurerm_data_factory.main.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "PipelineRuns"
  }

  enabled_log {
    category = "ActivityRuns"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}
