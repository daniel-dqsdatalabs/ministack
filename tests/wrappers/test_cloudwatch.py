from datetime import datetime

import pytest

from wrappers.cloudwatch import CloudWatchWrapper


@pytest.fixture
def wrapper(boto3_client):
    return CloudWatchWrapper()


def test_put_metric_data(wrapper, boto3_client):
    wrapper.put_metric_data("ns", "m", 1.0, "Count")
    boto3_client.put_metric_data.assert_called_once_with(
        Namespace="ns",
        MetricData=[{"MetricName": "m", "Value": 1.0, "Unit": "Count"}],
    )


def test_list_metrics(wrapper, boto3_client):
    boto3_client.list_metrics.return_value = {"Metrics": [{"MetricName": "m"}]}
    assert wrapper.list_metrics("ns") == [{"MetricName": "m"}]
    boto3_client.list_metrics.assert_called_once_with(Namespace="ns")


def test_get_metric_statistics(wrapper, boto3_client):
    boto3_client.get_metric_statistics.return_value = {"Datapoints": [{"Sum": 1}]}
    start, end = datetime(2026, 1, 1), datetime(2026, 1, 2)
    result = wrapper.get_metric_statistics("ns", "m", start, end, 60, "Sum")
    assert result == [{"Sum": 1}]
    boto3_client.get_metric_statistics.assert_called_once_with(
        Namespace="ns",
        MetricName="m",
        StartTime=start,
        EndTime=end,
        Period=60,
        Statistics=["Sum"],
    )


def test_get_metric_data(wrapper, boto3_client):
    boto3_client.get_metric_data.return_value = {"MetricDataResults": [{"Id": "q1"}]}
    start, end = datetime(2026, 1, 1), datetime(2026, 1, 2)
    assert wrapper.get_metric_data("ns", "m", start, end, 60, "Sum") == {"Id": "q1"}


def test_put_metric_alarm(wrapper, boto3_client):
    wrapper.put_metric_alarm("a", "ns", "m", 1.0, "GreaterThanThreshold", 60, 1, "Sum")
    boto3_client.put_metric_alarm.assert_called_once_with(
        AlarmName="a",
        Namespace="ns",
        MetricName="m",
        Threshold=1.0,
        ComparisonOperator="GreaterThanThreshold",
        Period=60,
        EvaluationPeriods=1,
        Statistic="Sum",
    )


def test_put_composite_alarm(wrapper, boto3_client):
    wrapper.put_composite_alarm("a", "ALARM(x)")
    boto3_client.put_composite_alarm.assert_called_once_with(AlarmName="a", AlarmRule="ALARM(x)")


def test_describe_alarms(wrapper, boto3_client):
    boto3_client.describe_alarms.return_value = {"MetricAlarms": [{"AlarmName": "a"}]}
    assert wrapper.describe_alarms() == [{"AlarmName": "a"}]


def test_describe_alarms_for_metric(wrapper, boto3_client):
    boto3_client.describe_alarms_for_metric.return_value = {"MetricAlarms": [{"AlarmName": "a"}]}
    assert wrapper.describe_alarms_for_metric("ns", "m") == [{"AlarmName": "a"}]


def test_describe_alarm_history(wrapper, boto3_client):
    boto3_client.describe_alarm_history.return_value = {"AlarmHistoryItems": [{"x": 1}]}
    assert wrapper.describe_alarm_history("a") == [{"x": 1}]


def test_set_alarm_state(wrapper, boto3_client):
    wrapper.set_alarm_state("a", "ALARM", "test")
    boto3_client.set_alarm_state.assert_called_once_with(AlarmName="a", StateValue="ALARM", StateReason="test")


def test_enable_alarm_actions(wrapper, boto3_client):
    wrapper.enable_alarm_actions("a")
    boto3_client.enable_alarm_actions.assert_called_once_with(AlarmNames=["a"])


def test_disable_alarm_actions(wrapper, boto3_client):
    wrapper.disable_alarm_actions("a")
    boto3_client.disable_alarm_actions.assert_called_once_with(AlarmNames=["a"])


def test_delete_alarm(wrapper, boto3_client):
    wrapper.delete_alarm("a")
    boto3_client.delete_alarms.assert_called_once_with(AlarmNames=["a"])


def test_put_dashboard(wrapper, boto3_client):
    wrapper.put_dashboard("d", {"widgets": []})
    boto3_client.put_dashboard.assert_called_once_with(DashboardName="d", DashboardBody='{"widgets": []}')


def test_get_dashboard(wrapper, boto3_client):
    boto3_client.get_dashboard.return_value = {"DashboardBody": '{"widgets": []}'}
    assert wrapper.get_dashboard("d") == {"widgets": []}


def test_list_dashboards(wrapper, boto3_client):
    boto3_client.list_dashboards.return_value = {"DashboardEntries": [{"DashboardName": "d"}]}
    assert wrapper.list_dashboards() == [{"DashboardName": "d"}]


def test_delete_dashboard(wrapper, boto3_client):
    wrapper.delete_dashboard("d")
    boto3_client.delete_dashboards.assert_called_once_with(DashboardNames=["d"])


def test_tag_resource(wrapper, boto3_client):
    wrapper.tag_resource("arn", {"k": "v"})
    boto3_client.tag_resource.assert_called_once_with(ResourceARN="arn", Tags=[{"Key": "k", "Value": "v"}])


def test_untag_resource(wrapper, boto3_client):
    wrapper.untag_resource("arn", ["k"])
    boto3_client.untag_resource.assert_called_once_with(ResourceARN="arn", TagKeys=["k"])


def test_list_tags_for_resource(wrapper, boto3_client):
    boto3_client.list_tags_for_resource.return_value = {"Tags": [{"Key": "k", "Value": "v"}]}
    assert wrapper.list_tags_for_resource("arn") == [{"Key": "k", "Value": "v"}]
