import json

import pytest

from wrappers.stepfunctions import StepFunctionsWrapper


@pytest.fixture
def wrapper(boto3_client):
    return StepFunctionsWrapper()


def test_create_state_machine(wrapper, boto3_client):
    boto3_client.create_state_machine.return_value = {"stateMachineArn": "arn"}
    assert wrapper.create_state_machine("sm", {"x": 1}, "role") == "arn"
    kwargs = boto3_client.create_state_machine.call_args.kwargs
    assert kwargs["name"] == "sm"
    assert kwargs["roleArn"] == "role"
    assert kwargs["type"] == "STANDARD"
    assert json.loads(kwargs["definition"]) == {"x": 1}


def test_update_state_machine(wrapper, boto3_client):
    wrapper.update_state_machine("arn", {"x": 1}, "role")
    kwargs = boto3_client.update_state_machine.call_args.kwargs
    assert kwargs["stateMachineArn"] == "arn"
    assert kwargs["roleArn"] == "role"
    assert json.loads(kwargs["definition"]) == {"x": 1}


def test_delete_state_machine(wrapper, boto3_client):
    wrapper.delete_state_machine("arn")
    boto3_client.delete_state_machine.assert_called_once_with(stateMachineArn="arn")


def test_describe_state_machine(wrapper, boto3_client):
    boto3_client.describe_state_machine.return_value = {"name": "sm"}
    assert wrapper.describe_state_machine("arn") == {"name": "sm"}


def test_describe_state_machine_for_execution(wrapper, boto3_client):
    boto3_client.describe_state_machine_for_execution.return_value = {"name": "sm"}
    assert wrapper.describe_state_machine_for_execution("exec-arn") == {"name": "sm"}


def test_list_state_machines(wrapper, boto3_client):
    boto3_client.list_state_machines.return_value = {"stateMachines": [{"name": "sm"}]}
    assert wrapper.list_state_machines() == [{"name": "sm"}]


def test_validate_state_machine_definition(wrapper, boto3_client):
    boto3_client.validate_state_machine_definition.return_value = {"result": "OK"}
    assert wrapper.validate_state_machine_definition({"x": 1}) == {"result": "OK"}


def test_publish_state_machine_version(wrapper, boto3_client):
    boto3_client.publish_state_machine_version.return_value = {"stateMachineVersionArn": "varn"}
    assert wrapper.publish_state_machine_version("arn") == "varn"


def test_delete_state_machine_version(wrapper, boto3_client):
    wrapper.delete_state_machine_version("varn")
    boto3_client.delete_state_machine_version.assert_called_once_with(stateMachineVersionArn="varn")


def test_list_state_machine_versions(wrapper, boto3_client):
    boto3_client.list_state_machine_versions.return_value = {"stateMachineVersions": [{"v": 1}]}
    assert wrapper.list_state_machine_versions("arn") == [{"v": 1}]


def test_create_state_machine_alias(wrapper, boto3_client):
    boto3_client.create_state_machine_alias.return_value = {"stateMachineAliasArn": "aarn"}
    result = wrapper.create_state_machine_alias("alias", [("varn", 100)])
    assert result == "aarn"
    kwargs = boto3_client.create_state_machine_alias.call_args.kwargs
    assert kwargs["routingConfiguration"] == [{"stateMachineVersionArn": "varn", "weight": 100}]


def test_update_state_machine_alias(wrapper, boto3_client):
    wrapper.update_state_machine_alias("aarn", [("varn", 100)])
    kwargs = boto3_client.update_state_machine_alias.call_args.kwargs
    assert kwargs["stateMachineAliasArn"] == "aarn"
    assert kwargs["routingConfiguration"] == [{"stateMachineVersionArn": "varn", "weight": 100}]


def test_delete_state_machine_alias(wrapper, boto3_client):
    wrapper.delete_state_machine_alias("aarn")
    boto3_client.delete_state_machine_alias.assert_called_once_with(stateMachineAliasArn="aarn")


def test_describe_state_machine_alias(wrapper, boto3_client):
    boto3_client.describe_state_machine_alias.return_value = {"name": "alias"}
    assert wrapper.describe_state_machine_alias("aarn") == {"name": "alias"}


def test_list_state_machine_aliases(wrapper, boto3_client):
    boto3_client.list_state_machine_aliases.return_value = {"stateMachineAliases": [{"a": 1}]}
    assert wrapper.list_state_machine_aliases("arn") == [{"a": 1}]


def test_start_execution(wrapper, boto3_client):
    boto3_client.start_execution.return_value = {"executionArn": "earn"}
    assert wrapper.start_execution("sarn", "exec", {"k": 1}) == "earn"
    kwargs = boto3_client.start_execution.call_args.kwargs
    assert json.loads(kwargs["input"]) == {"k": 1}


def test_start_sync_execution(wrapper, boto3_client):
    boto3_client.start_sync_execution.return_value = {"status": "SUCCEEDED"}
    assert wrapper.start_sync_execution("sarn", "exec", {"k": 1}) == {"status": "SUCCEEDED"}


def test_stop_execution(wrapper, boto3_client):
    wrapper.stop_execution("earn", "Err", "Cause")
    boto3_client.stop_execution.assert_called_once_with(executionArn="earn", error="Err", cause="Cause")


def test_describe_execution(wrapper, boto3_client):
    boto3_client.describe_execution.return_value = {"status": "RUNNING"}
    assert wrapper.describe_execution("earn") == {"status": "RUNNING"}


def test_list_executions(wrapper, boto3_client):
    boto3_client.list_executions.return_value = {"executions": [{"name": "e"}]}
    assert wrapper.list_executions("sarn") == [{"name": "e"}]


def test_get_execution_history(wrapper, boto3_client):
    boto3_client.get_execution_history.return_value = {"events": [{"id": 1}]}
    assert wrapper.get_execution_history("earn") == [{"id": 1}]


def test_create_activity(wrapper, boto3_client):
    boto3_client.create_activity.return_value = {"activityArn": "aarn"}
    assert wrapper.create_activity("act") == "aarn"


def test_delete_activity(wrapper, boto3_client):
    wrapper.delete_activity("aarn")
    boto3_client.delete_activity.assert_called_once_with(activityArn="aarn")


def test_describe_activity(wrapper, boto3_client):
    boto3_client.describe_activity.return_value = {"name": "act"}
    assert wrapper.describe_activity("aarn") == {"name": "act"}


def test_list_activities(wrapper, boto3_client):
    boto3_client.list_activities.return_value = {"activities": [{"name": "a"}]}
    assert wrapper.list_activities() == [{"name": "a"}]


def test_get_activity_task(wrapper, boto3_client):
    boto3_client.get_activity_task.return_value = {"taskToken": "tok"}
    assert wrapper.get_activity_task("aarn", "worker") == {"taskToken": "tok"}


def test_send_task_success(wrapper, boto3_client):
    wrapper.send_task_success("tok", {"k": 1})
    kwargs = boto3_client.send_task_success.call_args.kwargs
    assert kwargs["taskToken"] == "tok"
    assert json.loads(kwargs["output"]) == {"k": 1}


def test_send_task_failure(wrapper, boto3_client):
    wrapper.send_task_failure("tok", "Err", "Cause")
    boto3_client.send_task_failure.assert_called_once_with(taskToken="tok", error="Err", cause="Cause")


def test_send_task_heartbeat(wrapper, boto3_client):
    wrapper.send_task_heartbeat("tok")
    boto3_client.send_task_heartbeat.assert_called_once_with(taskToken="tok")


def test_test_state(wrapper, boto3_client):
    boto3_client.test_state.return_value = {"status": "SUCCEEDED"}
    result = wrapper.test_state({"x": 1}, "role", {"in": 1})
    assert result == {"status": "SUCCEEDED"}
    kwargs = boto3_client.test_state.call_args.kwargs
    assert json.loads(kwargs["definition"]) == {"x": 1}
    assert json.loads(kwargs["input"]) == {"in": 1}


def test_tag_resource(wrapper, boto3_client):
    wrapper.tag_resource("arn", {"k": "v"})
    boto3_client.tag_resource.assert_called_once_with(resourceArn="arn", tags=[{"key": "k", "value": "v"}])


def test_untag_resource(wrapper, boto3_client):
    wrapper.untag_resource("arn", ["k"])
    boto3_client.untag_resource.assert_called_once_with(resourceArn="arn", tagKeys=["k"])


def test_list_tags_for_resource(wrapper, boto3_client):
    boto3_client.list_tags_for_resource.return_value = {"tags": [{"key": "k", "value": "v"}]}
    assert wrapper.list_tags_for_resource("arn") == [{"key": "k", "value": "v"}]
