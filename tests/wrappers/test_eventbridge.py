import json

import pytest

from wrappers.eventbridge import EventBridgeWrapper


@pytest.fixture
def wrapper(boto3_client):
    return EventBridgeWrapper()


# Event buses


def test_create_event_bus(wrapper, boto3_client):
    boto3_client.create_event_bus.return_value = {"EventBusArn": "arn:b"}
    assert wrapper.create_event_bus("b") == "arn:b"


def test_update_event_bus(wrapper, boto3_client):
    wrapper.update_event_bus("b", description="desc")
    boto3_client.update_event_bus.assert_called_once_with(Name="b", Description="desc")


def test_delete_event_bus(wrapper, boto3_client):
    wrapper.delete_event_bus("b")
    boto3_client.delete_event_bus.assert_called_once_with(Name="b")


def test_describe_event_bus(wrapper, boto3_client):
    boto3_client.describe_event_bus.return_value = {"Name": "default"}
    assert wrapper.describe_event_bus() == {"Name": "default"}


def test_list_event_buses(wrapper, boto3_client):
    boto3_client.list_event_buses.return_value = {"EventBuses": [{"Name": "default"}]}
    assert wrapper.list_event_buses() == [{"Name": "default"}]


# Rules


def test_put_rule(wrapper, boto3_client):
    boto3_client.put_rule.return_value = {"RuleArn": "arn:r"}
    assert wrapper.put_rule("r", event_pattern={"source": ["aws.s3"]}) == "arn:r"
    kwargs = boto3_client.put_rule.call_args.kwargs
    assert json.loads(kwargs["EventPattern"]) == {"source": ["aws.s3"]}


def test_delete_rule(wrapper, boto3_client):
    wrapper.delete_rule("r")
    boto3_client.delete_rule.assert_called_once_with(Name="r")


def test_list_rules(wrapper, boto3_client):
    boto3_client.list_rules.return_value = {"Rules": [{"Name": "r"}]}
    assert wrapper.list_rules() == [{"Name": "r"}]


def test_describe_rule(wrapper, boto3_client):
    boto3_client.describe_rule.return_value = {"Name": "r"}
    assert wrapper.describe_rule("r") == {"Name": "r"}


def test_enable_rule(wrapper, boto3_client):
    wrapper.enable_rule("r")
    boto3_client.enable_rule.assert_called_once_with(Name="r")


def test_disable_rule(wrapper, boto3_client):
    wrapper.disable_rule("r")
    boto3_client.disable_rule.assert_called_once_with(Name="r")


# Targets


def test_put_targets(wrapper, boto3_client):
    boto3_client.put_targets.return_value = {"FailedEntryCount": 0}
    result = wrapper.put_targets("r", [{"Id": "t1", "Arn": "arn:t"}])
    assert result == {"FailedEntryCount": 0}


def test_remove_targets(wrapper, boto3_client):
    boto3_client.remove_targets.return_value = {"FailedEntryCount": 0}
    assert wrapper.remove_targets("r", ["t1"]) == {"FailedEntryCount": 0}


def test_list_targets_by_rule(wrapper, boto3_client):
    boto3_client.list_targets_by_rule.return_value = {"Targets": [{"Id": "t1"}]}
    assert wrapper.list_targets_by_rule("r") == [{"Id": "t1"}]


def test_list_rule_names_by_target(wrapper, boto3_client):
    boto3_client.list_rule_names_by_target.return_value = {"RuleNames": ["r"]}
    assert wrapper.list_rule_names_by_target("arn:t") == ["r"]


# Events


def test_put_events_with_dict_detail(wrapper, boto3_client):
    boto3_client.put_events.return_value = {"FailedEntryCount": 0}
    wrapper.put_events([{"Source": "s", "DetailType": "t", "Detail": {"k": 1}}])
    kwargs = boto3_client.put_events.call_args.kwargs
    assert json.loads(kwargs["Entries"][0]["Detail"]) == {"k": 1}


def test_put_partner_events(wrapper, boto3_client):
    boto3_client.put_partner_events.return_value = {"FailedEntryCount": 0}
    wrapper.put_partner_events([{"Source": "s", "DetailType": "t", "Detail": {"k": 1}}])
    kwargs = boto3_client.put_partner_events.call_args.kwargs
    assert json.loads(kwargs["Entries"][0]["Detail"]) == {"k": 1}


def test_test_event_pattern(wrapper, boto3_client):
    boto3_client.test_event_pattern.return_value = {"Result": True}
    assert wrapper.test_event_pattern({"source": ["aws.s3"]}, {"source": "aws.s3"}) is True


# Permissions


def test_put_permission(wrapper, boto3_client):
    wrapper.put_permission("sid", "events:PutEvents", "123")
    boto3_client.put_permission.assert_called_once_with(StatementId="sid", Action="events:PutEvents", Principal="123")


def test_remove_permission(wrapper, boto3_client):
    wrapper.remove_permission("sid")
    boto3_client.remove_permission.assert_called_once_with(StatementId="sid")


# Archives


def test_create_archive(wrapper, boto3_client):
    boto3_client.create_archive.return_value = {"ArchiveArn": "arn:a"}
    assert wrapper.create_archive("a", "arn:b") == "arn:a"


def test_update_archive(wrapper, boto3_client):
    wrapper.update_archive("a", retention_days=30)
    boto3_client.update_archive.assert_called_once_with(ArchiveName="a", RetentionDays=30)


def test_delete_archive(wrapper, boto3_client):
    wrapper.delete_archive("a")
    boto3_client.delete_archive.assert_called_once_with(ArchiveName="a")


def test_describe_archive(wrapper, boto3_client):
    boto3_client.describe_archive.return_value = {"ArchiveName": "a"}
    assert wrapper.describe_archive("a") == {"ArchiveName": "a"}


def test_list_archives(wrapper, boto3_client):
    boto3_client.list_archives.return_value = {"Archives": [{"ArchiveName": "a"}]}
    assert wrapper.list_archives() == [{"ArchiveName": "a"}]


# Replays


def test_start_replay(wrapper, boto3_client):
    boto3_client.start_replay.return_value = {"ReplayArn": "arn:r"}
    result = wrapper.start_replay("r", "arn:src", "2026-01-01", "2026-01-02", {"Arn": "arn:b"})
    assert result == "arn:r"


def test_cancel_replay(wrapper, boto3_client):
    wrapper.cancel_replay("r")
    boto3_client.cancel_replay.assert_called_once_with(ReplayName="r")


def test_describe_replay(wrapper, boto3_client):
    boto3_client.describe_replay.return_value = {"ReplayName": "r"}
    assert wrapper.describe_replay("r") == {"ReplayName": "r"}


def test_list_replays(wrapper, boto3_client):
    boto3_client.list_replays.return_value = {"Replays": [{"ReplayName": "r"}]}
    assert wrapper.list_replays() == [{"ReplayName": "r"}]


# Endpoints


def test_create_endpoint(wrapper, boto3_client):
    boto3_client.create_endpoint.return_value = {"Arn": "arn:e"}
    result = wrapper.create_endpoint("e", {"FailoverConfig": {}}, [{"EventBusArn": "arn:b"}])
    assert result == "arn:e"


def test_update_endpoint(wrapper, boto3_client):
    wrapper.update_endpoint("e")
    boto3_client.update_endpoint.assert_called_once_with(Name="e")


def test_delete_endpoint(wrapper, boto3_client):
    wrapper.delete_endpoint("e")
    boto3_client.delete_endpoint.assert_called_once_with(Name="e")


def test_describe_endpoint(wrapper, boto3_client):
    boto3_client.describe_endpoint.return_value = {"Name": "e"}
    assert wrapper.describe_endpoint("e") == {"Name": "e"}


def test_list_endpoints(wrapper, boto3_client):
    boto3_client.list_endpoints.return_value = {"Endpoints": [{"Name": "e"}]}
    assert wrapper.list_endpoints() == [{"Name": "e"}]


# Event sources


def test_activate_event_source(wrapper, boto3_client):
    wrapper.activate_event_source("s")
    boto3_client.activate_event_source.assert_called_once_with(Name="s")


def test_deactivate_event_source(wrapper, boto3_client):
    wrapper.deactivate_event_source("s")
    boto3_client.deactivate_event_source.assert_called_once_with(Name="s")


def test_describe_event_source(wrapper, boto3_client):
    boto3_client.describe_event_source.return_value = {"Name": "s"}
    assert wrapper.describe_event_source("s") == {"Name": "s"}


def test_list_event_sources(wrapper, boto3_client):
    boto3_client.list_event_sources.return_value = {"EventSources": [{"Name": "s"}]}
    assert wrapper.list_event_sources() == [{"Name": "s"}]


# Partner event sources


def test_create_partner_event_source(wrapper, boto3_client):
    boto3_client.create_partner_event_source.return_value = {"EventSourceArn": "arn:p"}
    assert wrapper.create_partner_event_source("p", "123") == "arn:p"


def test_delete_partner_event_source(wrapper, boto3_client):
    wrapper.delete_partner_event_source("p", "123")
    boto3_client.delete_partner_event_source.assert_called_once_with(Name="p", Account="123")


def test_describe_partner_event_source(wrapper, boto3_client):
    boto3_client.describe_partner_event_source.return_value = {"Name": "p"}
    assert wrapper.describe_partner_event_source("p") == {"Name": "p"}


def test_list_partner_event_sources(wrapper, boto3_client):
    boto3_client.list_partner_event_sources.return_value = {"PartnerEventSources": [{"Name": "p"}]}
    assert wrapper.list_partner_event_sources() == [{"Name": "p"}]


def test_list_partner_event_source_accounts(wrapper, boto3_client):
    boto3_client.list_partner_event_source_accounts.return_value = {"PartnerEventSourceAccounts": [{"Account": "123"}]}
    assert wrapper.list_partner_event_source_accounts("p") == [{"Account": "123"}]


# Connections


def test_create_connection(wrapper, boto3_client):
    boto3_client.create_connection.return_value = {"ConnectionArn": "arn:c"}
    assert wrapper.create_connection("c", "API_KEY", {"ApiKeyAuthParameters": {}}) == "arn:c"


def test_update_connection(wrapper, boto3_client):
    wrapper.update_connection("c", authorization_type="API_KEY")
    boto3_client.update_connection.assert_called_once_with(Name="c", AuthorizationType="API_KEY")


def test_delete_connection(wrapper, boto3_client):
    wrapper.delete_connection("c")
    boto3_client.delete_connection.assert_called_once_with(Name="c")


def test_describe_connection(wrapper, boto3_client):
    boto3_client.describe_connection.return_value = {"Name": "c"}
    assert wrapper.describe_connection("c") == {"Name": "c"}


def test_list_connections(wrapper, boto3_client):
    boto3_client.list_connections.return_value = {"Connections": [{"Name": "c"}]}
    assert wrapper.list_connections() == [{"Name": "c"}]


def test_deauthorize_connection(wrapper, boto3_client):
    wrapper.deauthorize_connection("c")
    boto3_client.deauthorize_connection.assert_called_once_with(Name="c")


# API destinations


def test_create_api_destination(wrapper, boto3_client):
    boto3_client.create_api_destination.return_value = {"ApiDestinationArn": "arn:d"}
    assert wrapper.create_api_destination("d", "arn:c", "https://x", "POST") == "arn:d"


def test_update_api_destination(wrapper, boto3_client):
    wrapper.update_api_destination("d", http_method="PUT")
    boto3_client.update_api_destination.assert_called_once_with(Name="d", HttpMethod="PUT")


def test_delete_api_destination(wrapper, boto3_client):
    wrapper.delete_api_destination("d")
    boto3_client.delete_api_destination.assert_called_once_with(Name="d")


def test_describe_api_destination(wrapper, boto3_client):
    boto3_client.describe_api_destination.return_value = {"Name": "d"}
    assert wrapper.describe_api_destination("d") == {"Name": "d"}


def test_list_api_destinations(wrapper, boto3_client):
    boto3_client.list_api_destinations.return_value = {"ApiDestinations": [{"Name": "d"}]}
    assert wrapper.list_api_destinations() == [{"Name": "d"}]


# Tags


def test_tag_resource(wrapper, boto3_client):
    wrapper.tag_resource("arn", {"k": "v"})
    boto3_client.tag_resource.assert_called_once_with(ResourceARN="arn", Tags=[{"Key": "k", "Value": "v"}])


def test_untag_resource(wrapper, boto3_client):
    wrapper.untag_resource("arn", ["k"])
    boto3_client.untag_resource.assert_called_once_with(ResourceARN="arn", TagKeys=["k"])


def test_list_tags_for_resource(wrapper, boto3_client):
    boto3_client.list_tags_for_resource.return_value = {"Tags": [{"Key": "k", "Value": "v"}]}
    assert wrapper.list_tags_for_resource("arn") == [{"Key": "k", "Value": "v"}]
