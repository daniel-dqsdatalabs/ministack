import json
import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EventBridgeWrapper:
    """Wrapper for the basic operations of EventBridge on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("events")

    # --- Event buses ---

    def create_event_bus(self, name: str, event_source_name: str = "") -> str:
        """Create an event bus and return its ARN."""

        kwargs: dict[str, Any] = {"Name": name}
        if event_source_name:
            kwargs["EventSourceName"] = event_source_name
        response = self._client.create_event_bus(**kwargs)
        arn: str = response["EventBusArn"]
        logger.info(f"[ok] event bus created: {name} -> {arn}")
        return arn

    def update_event_bus(self, name: str, description: str = "") -> None:
        """Update an event bus."""

        kwargs: dict[str, Any] = {"Name": name}
        if description:
            kwargs["Description"] = description
        self._client.update_event_bus(**kwargs)
        logger.info(f"[ok] event bus updated: {name}")

    def delete_event_bus(self, name: str) -> None:
        """Delete an event bus by name."""

        self._client.delete_event_bus(Name=name)
        logger.info(f"[ok] event bus deleted: {name}")

    def describe_event_bus(self, name: str = "default") -> dict[str, Any]:
        """Describe an event bus."""

        response: dict[str, Any] = self._client.describe_event_bus(Name=name)
        logger.info(f"[ok] event bus described: {name}")
        return response

    def list_event_buses(self) -> list[dict[str, Any]]:
        """List all event buses."""

        response = self._client.list_event_buses()
        buses: list[dict[str, Any]] = response.get("EventBuses", [])
        logger.info(f"[ok] event buses listed ({len(buses)} found)")
        return buses

    # --- Rules ---

    def put_rule(
        self,
        name: str,
        event_pattern: dict[str, Any] | None = None,
        schedule_expression: str = "",
        event_bus_name: str = "",
        state: str = "ENABLED",
    ) -> str:
        """Create or update a rule and return its ARN."""

        kwargs: dict[str, Any] = {"Name": name, "State": state}
        if event_pattern:
            kwargs["EventPattern"] = json.dumps(event_pattern)
        if schedule_expression:
            kwargs["ScheduleExpression"] = schedule_expression
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        response = self._client.put_rule(**kwargs)
        arn: str = response["RuleArn"]
        logger.info(f"[ok] rule put: {name} -> {arn}")
        return arn

    def delete_rule(self, name: str, event_bus_name: str = "") -> None:
        """Delete a rule."""

        kwargs: dict[str, Any] = {"Name": name}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        self._client.delete_rule(**kwargs)
        logger.info(f"[ok] rule deleted: {name}")

    def list_rules(self, event_bus_name: str = "") -> list[dict[str, Any]]:
        """List rules on an event bus."""

        kwargs: dict[str, Any] = {}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        response = self._client.list_rules(**kwargs)
        rules: list[dict[str, Any]] = response.get("Rules", [])
        logger.info(f"[ok] rules listed ({len(rules)} found)")
        return rules

    def describe_rule(self, name: str, event_bus_name: str = "") -> dict[str, Any]:
        """Describe a rule."""

        kwargs: dict[str, Any] = {"Name": name}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        response: dict[str, Any] = self._client.describe_rule(**kwargs)
        logger.info(f"[ok] rule described: {name}")
        return response

    def enable_rule(self, name: str, event_bus_name: str = "") -> None:
        """Enable a rule."""

        kwargs: dict[str, Any] = {"Name": name}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        self._client.enable_rule(**kwargs)
        logger.info(f"[ok] rule enabled: {name}")

    def disable_rule(self, name: str, event_bus_name: str = "") -> None:
        """Disable a rule."""

        kwargs: dict[str, Any] = {"Name": name}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        self._client.disable_rule(**kwargs)
        logger.info(f"[ok] rule disabled: {name}")

    # --- Targets ---

    def put_targets(
        self, rule_name: str, targets: list[dict[str, Any]], event_bus_name: str = ""
    ) -> dict[str, Any]:
        """Add or update targets for a rule."""

        kwargs: dict[str, Any] = {"Rule": rule_name, "Targets": targets}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        response: dict[str, Any] = self._client.put_targets(**kwargs)
        failed = response.get("FailedEntryCount", 0)
        logger.info(f"[ok] targets put: {rule_name} ({len(targets)} sent, {failed} failed)")
        return response

    def remove_targets(
        self, rule_name: str, target_ids: list[str], event_bus_name: str = ""
    ) -> dict[str, Any]:
        """Remove targets from a rule."""

        kwargs: dict[str, Any] = {"Rule": rule_name, "Ids": target_ids}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        response: dict[str, Any] = self._client.remove_targets(**kwargs)
        logger.info(f"[ok] targets removed: {rule_name} ({len(target_ids)} ids)")
        return response

    def list_targets_by_rule(
        self, rule_name: str, event_bus_name: str = ""
    ) -> list[dict[str, Any]]:
        """List targets attached to a rule."""

        kwargs: dict[str, Any] = {"Rule": rule_name}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        response = self._client.list_targets_by_rule(**kwargs)
        targets: list[dict[str, Any]] = response.get("Targets", [])
        logger.info(f"[ok] targets listed: {rule_name} ({len(targets)} found)")
        return targets

    def list_rule_names_by_target(
        self, target_arn: str, event_bus_name: str = ""
    ) -> list[str]:
        """List rule names that route to a given target."""

        kwargs: dict[str, Any] = {"TargetArn": target_arn}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        response = self._client.list_rule_names_by_target(**kwargs)
        names: list[str] = response.get("RuleNames", [])
        logger.info(f"[ok] rule names by target: {target_arn} ({len(names)} found)")
        return names

    # --- Events ---

    def put_events(self, entries: list[dict[str, Any]]) -> dict[str, Any]:
        """Send events. Each entry: {Source, DetailType, Detail (dict|str), EventBusName?, Resources?}."""

        aws_entries: list[dict[str, Any]] = []
        for entry in entries:
            normalized = {**entry}
            detail = normalized.get("Detail")
            if isinstance(detail, dict):
                normalized["Detail"] = json.dumps(detail)
            aws_entries.append(normalized)
        response: dict[str, Any] = self._client.put_events(Entries=aws_entries)
        failed = response.get("FailedEntryCount", 0)
        logger.info(f"[ok] events put ({len(aws_entries)} sent, {failed} failed)")
        return response

    def put_partner_events(self, entries: list[dict[str, Any]]) -> dict[str, Any]:
        """Send partner events."""

        aws_entries: list[dict[str, Any]] = []
        for entry in entries:
            normalized = {**entry}
            detail = normalized.get("Detail")
            if isinstance(detail, dict):
                normalized["Detail"] = json.dumps(detail)
            aws_entries.append(normalized)
        response: dict[str, Any] = self._client.put_partner_events(Entries=aws_entries)
        logger.info(f"[ok] partner events put ({len(aws_entries)} sent)")
        return response

    def test_event_pattern(self, event_pattern: dict[str, Any], event: dict[str, Any]) -> bool:
        """Test whether an event matches a pattern."""

        response = self._client.test_event_pattern(
            EventPattern=json.dumps(event_pattern),
            Event=json.dumps(event),
        )
        result: bool = response.get("Result", False)
        logger.info(f"[ok] event pattern tested: result={result}")
        return result

    # --- Permissions ---

    def put_permission(
        self,
        statement_id: str,
        action: str,
        principal: str,
        event_bus_name: str = "",
    ) -> None:
        """Grant another account permission to put events."""

        kwargs: dict[str, Any] = {
            "StatementId": statement_id,
            "Action": action,
            "Principal": principal,
        }
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        self._client.put_permission(**kwargs)
        logger.info(f"[ok] permission granted: {statement_id} to {principal}")

    def remove_permission(self, statement_id: str, event_bus_name: str = "") -> None:
        """Revoke a previously granted permission."""

        kwargs: dict[str, Any] = {"StatementId": statement_id}
        if event_bus_name:
            kwargs["EventBusName"] = event_bus_name
        self._client.remove_permission(**kwargs)
        logger.info(f"[ok] permission removed: {statement_id}")

    # --- Archives ---

    def create_archive(
        self,
        archive_name: str,
        event_source_arn: str,
        event_pattern: dict[str, Any] | None = None,
        retention_days: int = 0,
    ) -> str:
        """Create an archive of events from an event bus."""

        kwargs: dict[str, Any] = {
            "ArchiveName": archive_name,
            "EventSourceArn": event_source_arn,
        }
        if event_pattern:
            kwargs["EventPattern"] = json.dumps(event_pattern)
        if retention_days:
            kwargs["RetentionDays"] = retention_days
        response = self._client.create_archive(**kwargs)
        arn: str = response["ArchiveArn"]
        logger.info(f"[ok] archive created: {archive_name} -> {arn}")
        return arn

    def update_archive(
        self,
        archive_name: str,
        event_pattern: dict[str, Any] | None = None,
        retention_days: int = 0,
    ) -> None:
        """Update an archive."""

        kwargs: dict[str, Any] = {"ArchiveName": archive_name}
        if event_pattern:
            kwargs["EventPattern"] = json.dumps(event_pattern)
        if retention_days:
            kwargs["RetentionDays"] = retention_days
        self._client.update_archive(**kwargs)
        logger.info(f"[ok] archive updated: {archive_name}")

    def delete_archive(self, archive_name: str) -> None:
        """Delete an archive."""

        self._client.delete_archive(ArchiveName=archive_name)
        logger.info(f"[ok] archive deleted: {archive_name}")

    def describe_archive(self, archive_name: str) -> dict[str, Any]:
        """Describe an archive."""

        response: dict[str, Any] = self._client.describe_archive(ArchiveName=archive_name)
        logger.info(f"[ok] archive described: {archive_name}")
        return response

    def list_archives(self) -> list[dict[str, Any]]:
        """List archives."""

        response = self._client.list_archives()
        archives: list[dict[str, Any]] = response.get("Archives", [])
        logger.info(f"[ok] archives listed ({len(archives)} found)")
        return archives

    # --- Replays ---

    def start_replay(
        self,
        replay_name: str,
        event_source_arn: str,
        event_start_time: str,
        event_end_time: str,
        destination: dict[str, Any],
    ) -> str:
        """Start replaying archived events and return the replay ARN."""

        response = self._client.start_replay(
            ReplayName=replay_name,
            EventSourceArn=event_source_arn,
            EventStartTime=event_start_time,
            EventEndTime=event_end_time,
            Destination=destination,
        )
        arn: str = response["ReplayArn"]
        logger.info(f"[ok] replay started: {replay_name} -> {arn}")
        return arn

    def cancel_replay(self, replay_name: str) -> None:
        """Cancel an in-progress replay."""

        self._client.cancel_replay(ReplayName=replay_name)
        logger.info(f"[ok] replay cancelled: {replay_name}")

    def describe_replay(self, replay_name: str) -> dict[str, Any]:
        """Describe a replay."""

        response: dict[str, Any] = self._client.describe_replay(ReplayName=replay_name)
        logger.info(f"[ok] replay described: {replay_name}")
        return response

    def list_replays(self) -> list[dict[str, Any]]:
        """List replays."""

        response = self._client.list_replays()
        replays: list[dict[str, Any]] = response.get("Replays", [])
        logger.info(f"[ok] replays listed ({len(replays)} found)")
        return replays

    # --- Endpoints ---

    def create_endpoint(
        self,
        name: str,
        routing_config: dict[str, Any],
        event_buses: list[dict[str, Any]],
    ) -> str:
        """Create a global endpoint and return its ARN."""

        response = self._client.create_endpoint(
            Name=name,
            RoutingConfig=routing_config,
            EventBuses=event_buses,
        )
        arn: str = response["Arn"]
        logger.info(f"[ok] endpoint created: {name} -> {arn}")
        return arn

    def update_endpoint(
        self,
        name: str,
        routing_config: dict[str, Any] | None = None,
        event_buses: list[dict[str, Any]] | None = None,
    ) -> None:
        """Update a global endpoint."""

        kwargs: dict[str, Any] = {"Name": name}
        if routing_config:
            kwargs["RoutingConfig"] = routing_config
        if event_buses:
            kwargs["EventBuses"] = event_buses
        self._client.update_endpoint(**kwargs)
        logger.info(f"[ok] endpoint updated: {name}")

    def delete_endpoint(self, name: str) -> None:
        """Delete a global endpoint."""

        self._client.delete_endpoint(Name=name)
        logger.info(f"[ok] endpoint deleted: {name}")

    def describe_endpoint(self, name: str) -> dict[str, Any]:
        """Describe a global endpoint."""

        response: dict[str, Any] = self._client.describe_endpoint(Name=name)
        logger.info(f"[ok] endpoint described: {name}")
        return response

    def list_endpoints(self) -> list[dict[str, Any]]:
        """List global endpoints."""

        response = self._client.list_endpoints()
        endpoints: list[dict[str, Any]] = response.get("Endpoints", [])
        logger.info(f"[ok] endpoints listed ({len(endpoints)} found)")
        return endpoints

    # --- Event sources ---

    def activate_event_source(self, name: str) -> None:
        """Activate a partner event source."""

        self._client.activate_event_source(Name=name)
        logger.info(f"[ok] event source activated: {name}")

    def deactivate_event_source(self, name: str) -> None:
        """Deactivate a partner event source."""

        self._client.deactivate_event_source(Name=name)
        logger.info(f"[ok] event source deactivated: {name}")

    def describe_event_source(self, name: str) -> dict[str, Any]:
        """Describe a partner event source."""

        response: dict[str, Any] = self._client.describe_event_source(Name=name)
        logger.info(f"[ok] event source described: {name}")
        return response

    def list_event_sources(self) -> list[dict[str, Any]]:
        """List partner event sources."""

        response = self._client.list_event_sources()
        sources: list[dict[str, Any]] = response.get("EventSources", [])
        logger.info(f"[ok] event sources listed ({len(sources)} found)")
        return sources

    # --- Partner event sources ---

    def create_partner_event_source(self, name: str, account: str) -> str:
        """Create a partner event source for a customer account."""

        response = self._client.create_partner_event_source(Name=name, Account=account)
        arn: str = response["EventSourceArn"]
        logger.info(f"[ok] partner event source created: {name} -> {arn}")
        return arn

    def delete_partner_event_source(self, name: str, account: str) -> None:
        """Delete a partner event source."""

        self._client.delete_partner_event_source(Name=name, Account=account)
        logger.info(f"[ok] partner event source deleted: {name}")

    def describe_partner_event_source(self, name: str) -> dict[str, Any]:
        """Describe a partner event source."""

        response: dict[str, Any] = self._client.describe_partner_event_source(Name=name)
        logger.info(f"[ok] partner event source described: {name}")
        return response

    def list_partner_event_sources(self, name_prefix: str = "") -> list[dict[str, Any]]:
        """List partner event sources matching a prefix."""

        response = self._client.list_partner_event_sources(NamePrefix=name_prefix)
        sources: list[dict[str, Any]] = response.get("PartnerEventSources", [])
        logger.info(f"[ok] partner event sources listed ({len(sources)} found)")
        return sources

    def list_partner_event_source_accounts(self, event_source_name: str) -> list[dict[str, Any]]:
        """List accounts subscribed to a partner event source."""

        response = self._client.list_partner_event_source_accounts(
            EventSourceName=event_source_name
        )
        accounts: list[dict[str, Any]] = response.get("PartnerEventSourceAccounts", [])
        logger.info(f"[ok] partner event source accounts listed: {event_source_name} ({len(accounts)} found)")
        return accounts

    # --- Connections ---

    def create_connection(
        self,
        name: str,
        authorization_type: str,
        auth_parameters: dict[str, Any],
        description: str = "",
    ) -> str:
        """Create a connection for API destinations and return its ARN."""

        kwargs: dict[str, Any] = {
            "Name": name,
            "AuthorizationType": authorization_type,
            "AuthParameters": auth_parameters,
        }
        if description:
            kwargs["Description"] = description
        response = self._client.create_connection(**kwargs)
        arn: str = response["ConnectionArn"]
        logger.info(f"[ok] connection created: {name} -> {arn}")
        return arn

    def update_connection(
        self,
        name: str,
        authorization_type: str = "",
        auth_parameters: dict[str, Any] | None = None,
    ) -> None:
        """Update a connection."""

        kwargs: dict[str, Any] = {"Name": name}
        if authorization_type:
            kwargs["AuthorizationType"] = authorization_type
        if auth_parameters:
            kwargs["AuthParameters"] = auth_parameters
        self._client.update_connection(**kwargs)
        logger.info(f"[ok] connection updated: {name}")

    def delete_connection(self, name: str) -> None:
        """Delete a connection."""

        self._client.delete_connection(Name=name)
        logger.info(f"[ok] connection deleted: {name}")

    def describe_connection(self, name: str) -> dict[str, Any]:
        """Describe a connection."""

        response: dict[str, Any] = self._client.describe_connection(Name=name)
        logger.info(f"[ok] connection described: {name}")
        return response

    def list_connections(self) -> list[dict[str, Any]]:
        """List connections."""

        response = self._client.list_connections()
        connections: list[dict[str, Any]] = response.get("Connections", [])
        logger.info(f"[ok] connections listed ({len(connections)} found)")
        return connections

    def deauthorize_connection(self, name: str) -> None:
        """Deauthorize a connection (clears its credentials)."""

        self._client.deauthorize_connection(Name=name)
        logger.info(f"[ok] connection deauthorized: {name}")

    # --- API destinations ---

    def create_api_destination(
        self,
        name: str,
        connection_arn: str,
        invocation_endpoint: str,
        http_method: str,
        invocation_rate_limit: int = 0,
    ) -> str:
        """Create an API destination and return its ARN."""

        kwargs: dict[str, Any] = {
            "Name": name,
            "ConnectionArn": connection_arn,
            "InvocationEndpoint": invocation_endpoint,
            "HttpMethod": http_method,
        }
        if invocation_rate_limit:
            kwargs["InvocationRateLimitPerSecond"] = invocation_rate_limit
        response = self._client.create_api_destination(**kwargs)
        arn: str = response["ApiDestinationArn"]
        logger.info(f"[ok] api destination created: {name} -> {arn}")
        return arn

    def update_api_destination(
        self,
        name: str,
        connection_arn: str = "",
        invocation_endpoint: str = "",
        http_method: str = "",
        invocation_rate_limit: int = 0,
    ) -> None:
        """Update an API destination."""

        kwargs: dict[str, Any] = {"Name": name}
        if connection_arn:
            kwargs["ConnectionArn"] = connection_arn
        if invocation_endpoint:
            kwargs["InvocationEndpoint"] = invocation_endpoint
        if http_method:
            kwargs["HttpMethod"] = http_method
        if invocation_rate_limit:
            kwargs["InvocationRateLimitPerSecond"] = invocation_rate_limit
        self._client.update_api_destination(**kwargs)
        logger.info(f"[ok] api destination updated: {name}")

    def delete_api_destination(self, name: str) -> None:
        """Delete an API destination."""

        self._client.delete_api_destination(Name=name)
        logger.info(f"[ok] api destination deleted: {name}")

    def describe_api_destination(self, name: str) -> dict[str, Any]:
        """Describe an API destination."""

        response: dict[str, Any] = self._client.describe_api_destination(Name=name)
        logger.info(f"[ok] api destination described: {name}")
        return response

    def list_api_destinations(self) -> list[dict[str, Any]]:
        """List API destinations."""

        response = self._client.list_api_destinations()
        destinations: list[dict[str, Any]] = response.get("ApiDestinations", [])
        logger.info(f"[ok] api destinations listed ({len(destinations)} found)")
        return destinations

    # --- Tags ---

    def tag_resource(self, resource_arn: str, tags: dict[str, str]) -> None:
        """Attach tags to an EventBridge resource."""

        self._client.tag_resource(
            ResourceARN=resource_arn,
            Tags=[{"Key": k, "Value": v} for k, v in tags.items()],
        )
        logger.info(f"[ok] resource tagged: {resource_arn} ({len(tags)} tags)")

    def untag_resource(self, resource_arn: str, tag_keys: list[str]) -> None:
        """Remove tags from an EventBridge resource."""

        self._client.untag_resource(ResourceARN=resource_arn, TagKeys=tag_keys)
        logger.info(f"[ok] resource untagged: {resource_arn} ({len(tag_keys)} keys)")

    def list_tags_for_resource(self, resource_arn: str) -> list[dict[str, str]]:
        """List tags attached to an EventBridge resource."""

        response = self._client.list_tags_for_resource(ResourceARN=resource_arn)
        tags: list[dict[str, str]] = response.get("Tags", [])
        logger.info(f"[ok] resource tags listed: {resource_arn} ({len(tags)} found)")
        return tags
