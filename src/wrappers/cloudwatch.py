import json
import logging
from datetime import datetime
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CloudWatchWrapper:
    """Wrapper for the basic operations of CloudWatch on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("cloudwatch")

    def put_metric_data(self, namespace: str, metric_name: str, value: float, unit: str) -> None:
        """Send metric data to CloudWatch."""

        self._client.put_metric_data(
            Namespace=namespace,
            MetricData=[
                {
                    "MetricName": metric_name,
                    "Value": value,
                    "Unit": unit,
                }
            ],
        )
        logger.info(f"[ok] metric sent: {namespace}.{metric_name}")

    def list_metrics(self, namespace: str) -> list[dict[str, Any]]:
        """List metrics available in a namespace."""

        response = self._client.list_metrics(Namespace=namespace)
        metrics: list[dict[str, Any]] = response.get("Metrics", [])
        logger.info(f"[ok] metrics listed: {namespace} ({len(metrics)} found)")
        return metrics

    def get_metric_statistics(
        self,
        namespace: str,
        metric_name: str,
        start_time: datetime,
        end_time: datetime,
        period: int,
        statistic: str,
    ) -> list[dict[str, Any]]:
        """Get aggregated statistics for a metric over a time window."""

        response = self._client.get_metric_statistics(
            Namespace=namespace,
            MetricName=metric_name,
            StartTime=start_time,
            EndTime=end_time,
            Period=period,
            Statistics=[statistic],
        )
        datapoints: list[dict[str, Any]] = response.get("Datapoints", [])
        logger.info(f"[ok] statistics fetched: {namespace}.{metric_name} ({len(datapoints)} points)")
        return datapoints

    def get_metric_data(
        self,
        namespace: str,
        metric_name: str,
        start_time: datetime,
        end_time: datetime,
        period: int,
        stat: str,
    ) -> dict[str, Any]:
        """Get metric data points for a single metric query."""

        response = self._client.get_metric_data(
            MetricDataQueries=[
                {
                    "Id": "q1",
                    "MetricStat": {
                        "Metric": {"Namespace": namespace, "MetricName": metric_name},
                        "Period": period,
                        "Stat": stat,
                    },
                }
            ],
            StartTime=start_time,
            EndTime=end_time,
        )
        result: dict[str, Any] = response.get("MetricDataResults", [{}])[0]
        logger.info(f"[ok] metric data fetched: {namespace}.{metric_name}")
        return result

    def put_metric_alarm(
        self,
        alarm_name: str,
        namespace: str,
        metric_name: str,
        threshold: float,
        comparison_operator: str,
        period: int,
        evaluation_periods: int,
        statistic: str,
    ) -> None:
        """Create or update a metric alarm."""

        self._client.put_metric_alarm(
            AlarmName=alarm_name,
            Namespace=namespace,
            MetricName=metric_name,
            Threshold=threshold,
            ComparisonOperator=comparison_operator,
            Period=period,
            EvaluationPeriods=evaluation_periods,
            Statistic=statistic,
        )
        logger.info(f"[ok] alarm created: {alarm_name}")

    def put_composite_alarm(self, alarm_name: str, alarm_rule: str) -> None:
        """Create or update a composite alarm from a rule expression."""

        self._client.put_composite_alarm(
            AlarmName=alarm_name,
            AlarmRule=alarm_rule,
        )
        logger.info(f"[ok] composite alarm created: {alarm_name}")

    def describe_alarms(self) -> list[dict[str, Any]]:
        """Describe all configured metric alarms."""

        response = self._client.describe_alarms()
        alarms: list[dict[str, Any]] = response.get("MetricAlarms", [])
        logger.info(f"[ok] alarms described ({len(alarms)} found)")
        return alarms

    def describe_alarms_for_metric(
        self, namespace: str, metric_name: str
    ) -> list[dict[str, Any]]:
        """Describe alarms associated with a specific metric."""

        response = self._client.describe_alarms_for_metric(
            Namespace=namespace,
            MetricName=metric_name,
        )
        alarms: list[dict[str, Any]] = response.get("MetricAlarms", [])
        logger.info(f"[ok] alarms for metric: {namespace}.{metric_name} ({len(alarms)} found)")
        return alarms

    def describe_alarm_history(self, alarm_name: str) -> list[dict[str, Any]]:
        """Describe the state-change history for an alarm."""

        response = self._client.describe_alarm_history(AlarmName=alarm_name)
        history: list[dict[str, Any]] = response.get("AlarmHistoryItems", [])
        logger.info(f"[ok] alarm history fetched: {alarm_name} ({len(history)} items)")
        return history

    def set_alarm_state(self, alarm_name: str, state_value: str, state_reason: str) -> None:
        """Force an alarm into a specific state (useful for testing)."""

        self._client.set_alarm_state(
            AlarmName=alarm_name,
            StateValue=state_value,
            StateReason=state_reason,
        )
        logger.info(f"[ok] alarm state set: {alarm_name} -> {state_value}")

    def enable_alarm_actions(self, alarm_name: str) -> None:
        """Enable actions for an alarm."""

        self._client.enable_alarm_actions(AlarmNames=[alarm_name])
        logger.info(f"[ok] alarm actions enabled: {alarm_name}")

    def disable_alarm_actions(self, alarm_name: str) -> None:
        """Disable actions for an alarm."""

        self._client.disable_alarm_actions(AlarmNames=[alarm_name])
        logger.info(f"[ok] alarm actions disabled: {alarm_name}")

    def delete_alarm(self, alarm_name: str) -> None:
        """Delete a metric alarm by name."""

        self._client.delete_alarms(AlarmNames=[alarm_name])
        logger.info(f"[ok] alarm deleted: {alarm_name}")

    def put_dashboard(self, dashboard_name: str, dashboard_body: dict[str, Any]) -> None:
        """Create or update a dashboard from a body definition."""

        self._client.put_dashboard(
            DashboardName=dashboard_name,
            DashboardBody=json.dumps(dashboard_body),
        )
        logger.info(f"[ok] dashboard saved: {dashboard_name}")

    def get_dashboard(self, dashboard_name: str) -> dict[str, Any]:
        """Get the body definition of a dashboard."""

        response = self._client.get_dashboard(DashboardName=dashboard_name)
        body: dict[str, Any] = json.loads(response.get("DashboardBody", "{}"))
        logger.info(f"[ok] dashboard fetched: {dashboard_name}")
        return body

    def list_dashboards(self) -> list[dict[str, Any]]:
        """List all dashboards."""

        response = self._client.list_dashboards()
        dashboards: list[dict[str, Any]] = response.get("DashboardEntries", [])
        logger.info(f"[ok] dashboards listed ({len(dashboards)} found)")
        return dashboards

    def delete_dashboard(self, dashboard_name: str) -> None:
        """Delete a dashboard by name."""

        self._client.delete_dashboards(DashboardNames=[dashboard_name])
        logger.info(f"[ok] dashboard deleted: {dashboard_name}")

    def tag_resource(self, resource_arn: str, tags: dict[str, str]) -> None:
        """Attach tags to a CloudWatch resource."""

        self._client.tag_resource(
            ResourceARN=resource_arn,
            Tags=[{"Key": k, "Value": v} for k, v in tags.items()],
        )
        logger.info(f"[ok] resource tagged: {resource_arn} ({len(tags)} tags)")

    def untag_resource(self, resource_arn: str, tag_keys: list[str]) -> None:
        """Remove tags from a CloudWatch resource."""

        self._client.untag_resource(
            ResourceARN=resource_arn,
            TagKeys=tag_keys,
        )
        logger.info(f"[ok] resource untagged: {resource_arn} ({len(tag_keys)} keys)")

    def list_tags_for_resource(self, resource_arn: str) -> list[dict[str, str]]:
        """List tags attached to a CloudWatch resource."""

        response = self._client.list_tags_for_resource(ResourceARN=resource_arn)
        tags: list[dict[str, str]] = response.get("Tags", [])
        logger.info(f"[ok] tags listed: {resource_arn} ({len(tags)} found)")
        return tags
