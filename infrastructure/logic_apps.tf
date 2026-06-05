resource "azurerm_logic_app_workflow" "ops_escalation" {
  name                = "logic-sql-ops-${local.name_suffix}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name

  tags = local.tags
}

resource "azurerm_logic_app_trigger_http_request" "common_alert_schema" {
  name         = "When_Azure_Monitor_alert_is_received"
  logic_app_id = azurerm_logic_app_workflow.ops_escalation.id

  schema = jsonencode({
    type = "object"
    properties = {
      schemaId = {
        type = "string"
      }
      data = {
        type = "object"
      }
    }
  })
}
