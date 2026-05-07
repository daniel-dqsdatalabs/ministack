import json
import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StepFunctionsWrapper:
    """Wrapper for the basic operations of Step Functions on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("stepfunctions")

    def create_state_machine(
        self,
        name: str,
        definition: dict[str, Any],
        role_arn: str,
        type: str = "STANDARD",
    ) -> str:
        """Create a state machine from an Amazon States Language definition."""

        response = self._client.create_state_machine(
            name=name,
            definition=json.dumps(definition),
            roleArn=role_arn,
            type=type,
        )
        arn: str = response["stateMachineArn"]
        logger.info(f"[ok] state machine created: {name} -> {arn}")
        return arn

    def update_state_machine(
        self,
        state_machine_arn: str,
        definition: dict[str, Any],
        role_arn: str,
    ) -> None:
        """Update the definition and role of an existing state machine."""

        self._client.update_state_machine(
            stateMachineArn=state_machine_arn,
            definition=json.dumps(definition),
            roleArn=role_arn,
        )
        logger.info(f"[ok] state machine updated: {state_machine_arn}")

    def delete_state_machine(self, state_machine_arn: str) -> None:
        """Delete a state machine by ARN."""

        self._client.delete_state_machine(stateMachineArn=state_machine_arn)
        logger.info(f"[ok] state machine deleted: {state_machine_arn}")

    def describe_state_machine(self, state_machine_arn: str) -> dict[str, Any]:
        """Describe a state machine by ARN."""

        response: dict[str, Any] = self._client.describe_state_machine(
            stateMachineArn=state_machine_arn
        )
        logger.info(f"[ok] state machine described: {state_machine_arn}")
        return response

    def describe_state_machine_for_execution(self, execution_arn: str) -> dict[str, Any]:
        """Describe the state machine associated with an execution."""

        response: dict[str, Any] = self._client.describe_state_machine_for_execution(
            executionArn=execution_arn
        )
        logger.info(f"[ok] state machine for execution described: {execution_arn}")
        return response

    def list_state_machines(self) -> list[dict[str, Any]]:
        """List all state machines."""

        response = self._client.list_state_machines()
        machines: list[dict[str, Any]] = response.get("stateMachines", [])
        logger.info(f"[ok] state machines listed ({len(machines)} found)")
        return machines

    def validate_state_machine_definition(
        self, definition: dict[str, Any], type: str = "STANDARD"
    ) -> dict[str, Any]:
        """Validate a state machine definition without creating it."""

        response: dict[str, Any] = self._client.validate_state_machine_definition(
            definition=json.dumps(definition),
            type=type,
        )
        logger.info(f"[ok] definition validated: result={response.get('result')}")
        return response

    def publish_state_machine_version(
        self, state_machine_arn: str, description: str = ""
    ) -> str:
        """Publish a new immutable version of a state machine."""

        kwargs: dict[str, Any] = {"stateMachineArn": state_machine_arn}
        if description:
            kwargs["description"] = description
        response = self._client.publish_state_machine_version(**kwargs)
        version_arn: str = response["stateMachineVersionArn"]
        logger.info(f"[ok] state machine version published: {version_arn}")
        return version_arn

    def delete_state_machine_version(self, state_machine_version_arn: str) -> None:
        """Delete a published state machine version."""

        self._client.delete_state_machine_version(
            stateMachineVersionArn=state_machine_version_arn
        )
        logger.info(f"[ok] state machine version deleted: {state_machine_version_arn}")

    def list_state_machine_versions(self, state_machine_arn: str) -> list[dict[str, Any]]:
        """List versions of a state machine."""

        response = self._client.list_state_machine_versions(stateMachineArn=state_machine_arn)
        versions: list[dict[str, Any]] = response.get("stateMachineVersions", [])
        logger.info(f"[ok] state machine versions listed: {state_machine_arn} ({len(versions)} found)")
        return versions

    def create_state_machine_alias(
        self,
        name: str,
        routing: list[tuple[str, int]],
        description: str = "",
    ) -> str:
        """Create an alias pointing to one or more state machine versions with weights."""

        kwargs: dict[str, Any] = {
            "name": name,
            "routingConfiguration": [
                {"stateMachineVersionArn": arn, "weight": weight} for arn, weight in routing
            ],
        }
        if description:
            kwargs["description"] = description
        response = self._client.create_state_machine_alias(**kwargs)
        alias_arn: str = response["stateMachineAliasArn"]
        logger.info(f"[ok] state machine alias created: {name} -> {alias_arn}")
        return alias_arn

    def update_state_machine_alias(
        self,
        alias_arn: str,
        routing: list[tuple[str, int]],
        description: str = "",
    ) -> None:
        """Update an alias's routing configuration."""

        kwargs: dict[str, Any] = {
            "stateMachineAliasArn": alias_arn,
            "routingConfiguration": [
                {"stateMachineVersionArn": arn, "weight": weight} for arn, weight in routing
            ],
        }
        if description:
            kwargs["description"] = description
        self._client.update_state_machine_alias(**kwargs)
        logger.info(f"[ok] state machine alias updated: {alias_arn}")

    def delete_state_machine_alias(self, alias_arn: str) -> None:
        """Delete a state machine alias."""

        self._client.delete_state_machine_alias(stateMachineAliasArn=alias_arn)
        logger.info(f"[ok] state machine alias deleted: {alias_arn}")

    def describe_state_machine_alias(self, alias_arn: str) -> dict[str, Any]:
        """Describe a state machine alias."""

        response: dict[str, Any] = self._client.describe_state_machine_alias(
            stateMachineAliasArn=alias_arn
        )
        logger.info(f"[ok] state machine alias described: {alias_arn}")
        return response

    def list_state_machine_aliases(self, state_machine_arn: str) -> list[dict[str, Any]]:
        """List aliases of a state machine."""

        response = self._client.list_state_machine_aliases(stateMachineArn=state_machine_arn)
        aliases: list[dict[str, Any]] = response.get("stateMachineAliases", [])
        logger.info(f"[ok] state machine aliases listed: {state_machine_arn} ({len(aliases)} found)")
        return aliases

    def start_execution(
        self,
        state_machine_arn: str,
        name: str,
        execution_input: dict[str, Any],
    ) -> str:
        """Start an asynchronous execution of a state machine."""

        response = self._client.start_execution(
            stateMachineArn=state_machine_arn,
            name=name,
            input=json.dumps(execution_input),
        )
        arn: str = response["executionArn"]
        logger.info(f"[ok] execution started: {name} -> {arn}")
        return arn

    def start_sync_execution(
        self,
        state_machine_arn: str,
        name: str,
        execution_input: dict[str, Any],
    ) -> dict[str, Any]:
        """Start a synchronous express execution and wait for the result."""

        response: dict[str, Any] = self._client.start_sync_execution(
            stateMachineArn=state_machine_arn,
            name=name,
            input=json.dumps(execution_input),
        )
        logger.info(f"[ok] sync execution finished: {name} status={response.get('status')}")
        return response

    def stop_execution(self, execution_arn: str, error: str, cause: str) -> None:
        """Stop a running execution with an error and cause."""

        self._client.stop_execution(
            executionArn=execution_arn,
            error=error,
            cause=cause,
        )
        logger.info(f"[ok] execution stopped: {execution_arn}")

    def describe_execution(self, execution_arn: str) -> dict[str, Any]:
        """Describe an execution by ARN."""

        response: dict[str, Any] = self._client.describe_execution(executionArn=execution_arn)
        logger.info(f"[ok] execution described: {execution_arn} status={response.get('status')}")
        return response

    def list_executions(self, state_machine_arn: str) -> list[dict[str, Any]]:
        """List executions for a state machine."""

        response = self._client.list_executions(stateMachineArn=state_machine_arn)
        executions: list[dict[str, Any]] = response.get("executions", [])
        logger.info(f"[ok] executions listed: {state_machine_arn} ({len(executions)} found)")
        return executions

    def get_execution_history(self, execution_arn: str) -> list[dict[str, Any]]:
        """Get the event history of an execution."""

        response = self._client.get_execution_history(executionArn=execution_arn)
        events: list[dict[str, Any]] = response.get("events", [])
        logger.info(f"[ok] execution history fetched: {execution_arn} ({len(events)} events)")
        return events

    def create_activity(self, name: str) -> str:
        """Create an activity worker target."""

        response = self._client.create_activity(name=name)
        arn: str = response["activityArn"]
        logger.info(f"[ok] activity created: {name} -> {arn}")
        return arn

    def delete_activity(self, activity_arn: str) -> None:
        """Delete an activity by ARN."""

        self._client.delete_activity(activityArn=activity_arn)
        logger.info(f"[ok] activity deleted: {activity_arn}")

    def describe_activity(self, activity_arn: str) -> dict[str, Any]:
        """Describe an activity by ARN."""

        response: dict[str, Any] = self._client.describe_activity(activityArn=activity_arn)
        logger.info(f"[ok] activity described: {activity_arn}")
        return response

    def list_activities(self) -> list[dict[str, Any]]:
        """List all activities."""

        response = self._client.list_activities()
        activities: list[dict[str, Any]] = response.get("activities", [])
        logger.info(f"[ok] activities listed ({len(activities)} found)")
        return activities

    def get_activity_task(self, activity_arn: str, worker_name: str) -> dict[str, Any]:
        """Poll for a task scheduled to an activity (long poll, blocks up to 60s)."""

        response: dict[str, Any] = self._client.get_activity_task(
            activityArn=activity_arn,
            workerName=worker_name,
        )
        token = response.get("taskToken")
        logger.info(f"[ok] activity task polled: {activity_arn} token={'yes' if token else 'no'}")
        return response

    def send_task_success(self, task_token: str, task_output: dict[str, Any]) -> None:
        """Report successful completion of an activity or callback task."""

        self._client.send_task_success(
            taskToken=task_token,
            output=json.dumps(task_output),
        )
        logger.info("[ok] task success sent")

    def send_task_failure(self, task_token: str, error: str, cause: str) -> None:
        """Report failure of an activity or callback task."""

        self._client.send_task_failure(
            taskToken=task_token,
            error=error,
            cause=cause,
        )
        logger.info(f"[ok] task failure sent: error={error}")

    def send_task_heartbeat(self, task_token: str) -> None:
        """Send a heartbeat for a long-running task to prevent timeout."""

        self._client.send_task_heartbeat(taskToken=task_token)
        logger.info("[ok] task heartbeat sent")

    def test_state(
        self,
        definition: dict[str, Any],
        role_arn: str,
        state_input: dict[str, Any],
    ) -> dict[str, Any]:
        """Test a single state definition with a given input."""

        response: dict[str, Any] = self._client.test_state(
            definition=json.dumps(definition),
            roleArn=role_arn,
            input=json.dumps(state_input),
        )
        logger.info(f"[ok] state tested: status={response.get('status')}")
        return response

    def tag_resource(self, resource_arn: str, tags: dict[str, str]) -> None:
        """Attach tags to a Step Functions resource."""

        self._client.tag_resource(
            resourceArn=resource_arn,
            tags=[{"key": k, "value": v} for k, v in tags.items()],
        )
        logger.info(f"[ok] resource tagged: {resource_arn} ({len(tags)} tags)")

    def untag_resource(self, resource_arn: str, tag_keys: list[str]) -> None:
        """Remove tags from a Step Functions resource."""

        self._client.untag_resource(
            resourceArn=resource_arn,
            tagKeys=tag_keys,
        )
        logger.info(f"[ok] resource untagged: {resource_arn} ({len(tag_keys)} keys)")

    def list_tags_for_resource(self, resource_arn: str) -> list[dict[str, str]]:
        """List tags attached to a Step Functions resource."""

        response = self._client.list_tags_for_resource(resourceArn=resource_arn)
        tags: list[dict[str, str]] = response.get("tags", [])
        logger.info(f"[ok] tags listed: {resource_arn} ({len(tags)} found)")
        return tags
