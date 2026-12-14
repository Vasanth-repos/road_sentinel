# Maintenance workflow report

Maintenance task API behavior is covered by synthetic dashboard tests, but the current `DashboardStore` is in-memory. Durable maintenance task, audit and region-jurisdiction persistence is not implemented; this remains an integration blocker for the complete authority workflow.
