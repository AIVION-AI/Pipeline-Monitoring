"""Composition root: the only place that wires repositories into services."""
from repositories import build_repositories
from services.execution_service import ExecutionService
from services.metrics_service import MetricsService
from services.query_service import QueryService
from services.pipeline_service import PipelineService
from services.alert_service import AlertService
from services.production_adapter import ProductionPipelineAdapter

repos = build_repositories()
alerts = AlertService(repos)
execution = ExecutionService(repos, alerts)
adapter = ProductionPipelineAdapter(repos, alerts)
metrics = MetricsService(repos)
queries = QueryService(repos)
pipelines = PipelineService(repos)
