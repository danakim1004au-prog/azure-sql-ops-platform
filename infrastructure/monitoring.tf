resource "azurerm_monitor_action_group" "ops" {
  name                = "ag-sql-ops-platform"
  resource_group_name = azurerm_resource_group.main.name
  short_name          = "sqlops"

  email_receiver {
    name          = "cloud-ops"
    email_address = var.alert_email
  }

  logic_app_receiver {
    name                    = "logic-app-escalation"
    resource_id             = azurerm_logic_app_workflow.ops_escalation.id
    callback_url            = azurerm_logic_app_trigger_http_request.common_alert_schema.callback_url
    use_common_alert_schema = true
  }

  tags = local.tags
}

resource "azurerm_monitor_scheduled_query_rules_alert_v2" "adf_pipeline_failures" {
  name                 = "adf-pipeline-failures"
  resource_group_name  = azurerm_resource_group.main.name
  location             = azurerm_resource_group.main.location
  scopes               = [azurerm_log_analytics_workspace.main.id]
  description          = "Detect failed ADF pipeline runs and trigger RB-002."
  severity             = 2
  evaluation_frequency = "PT5M"
  window_duration      = "PT15M"
  enabled              = true

  criteria {
    query                   = <<-KQL
      ADFPipelineRun
      | where Status == "Failed"
      | summarize FailedRuns = count() by bin(TimeGenerated, 5m)
    KQL
    time_aggregation_method = "Total"
    metric_measure_column   = "FailedRuns"
    operator                = "GreaterThan"
    threshold               = 0
  }

  action {
    action_groups = [azurerm_monitor_action_group.ops.id]
  }

  tags = local.tags
}

resource "azurerm_monitor_scheduled_query_rules_alert_v2" "keyvault_secret_expiry" {
  name                 = "keyvault-secret-expiry"
  resource_group_name  = azurerm_resource_group.main.name
  location             = azurerm_resource_group.main.location
  scopes               = [azurerm_log_analytics_workspace.main.id]
  description          = "Detect Key Vault secret lifecycle events for RB-003 review."
  severity             = 3
  evaluation_frequency = "PT1H"
  window_duration      = "PT1H"
  enabled              = true

  criteria {
    query                   = <<-KQL
      AzureDiagnostics
      | where ResourceProvider == "MICROSOFT.KEYVAULT"
      | where OperationName has_any ("SecretNearExpiry", "SecretExpired", "CertificateNearExpiry", "CertificateExpired")
      | summarize ExpiryEvents = count() by bin(TimeGenerated, 1h)
    KQL
    time_aggregation_method = "Total"
    metric_measure_column   = "ExpiryEvents"
    operator                = "GreaterThan"
    threshold               = 0
  }

  action {
    action_groups = [azurerm_monitor_action_group.ops.id]
  }

  tags = local.tags
}

resource "azurerm_monitor_metric_alert" "sql_dtu_high" {
  name                = "sql-dtu-high"
  resource_group_name = azurerm_resource_group.main.name
  scopes              = [azurerm_mssql_database.main.id]
  description         = "DTU consumption above 80 percent for 15 minutes."
  severity            = 2
  frequency           = "PT5M"
  window_size         = "PT15M"

  criteria {
    metric_namespace = "Microsoft.Sql/servers/databases"
    metric_name      = "dtu_consumption_percent"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 80
  }

  action {
    action_group_id = azurerm_monitor_action_group.ops.id
  }

  tags = local.tags
}

resource "azurerm_monitor_metric_alert" "sql_storage_high" {
  name                = "sql-storage-high"
  resource_group_name = azurerm_resource_group.main.name
  scopes              = [azurerm_mssql_database.main.id]
  description         = "Database storage above 85 percent."
  severity            = 2
  frequency           = "PT5M"
  window_size         = "PT15M"

  criteria {
    metric_namespace = "Microsoft.Sql/servers/databases"
    metric_name      = "storage_percent"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 85
  }

  action {
    action_group_id = azurerm_monitor_action_group.ops.id
  }

  tags = local.tags
}
