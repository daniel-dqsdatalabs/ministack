import json

import pytest

from wrappers.secretsmanager import SecretsManagerWrapper


@pytest.fixture
def wrapper(boto3_client):
    return SecretsManagerWrapper()


def test_create_secret_string(wrapper, boto3_client):
    boto3_client.create_secret.return_value = {"ARN": "arn:s"}
    assert wrapper.create_secret("s", "value") == "arn:s"
    kwargs = boto3_client.create_secret.call_args.kwargs
    assert kwargs["Name"] == "s"
    assert kwargs["SecretString"] == "value"


def test_create_secret_dict(wrapper, boto3_client):
    boto3_client.create_secret.return_value = {"ARN": "arn:s"}
    wrapper.create_secret("s", {"k": "v"})
    kwargs = boto3_client.create_secret.call_args.kwargs
    assert json.loads(kwargs["SecretString"]) == {"k": "v"}


def test_update_secret(wrapper, boto3_client):
    wrapper.update_secret("s", "value")
    kwargs = boto3_client.update_secret.call_args.kwargs
    assert kwargs["SecretId"] == "s"
    assert kwargs["SecretString"] == "value"


def test_put_secret_value(wrapper, boto3_client):
    boto3_client.put_secret_value.return_value = {"VersionId": "v1"}
    assert wrapper.put_secret_value("s", "value") == "v1"


def test_get_secret_value(wrapper, boto3_client):
    boto3_client.get_secret_value.return_value = {"SecretString": "value"}
    assert wrapper.get_secret_value("s") == "value"


def test_batch_get_secret_value(wrapper, boto3_client):
    boto3_client.batch_get_secret_value.return_value = {"SecretValues": [{"Name": "s"}]}
    assert wrapper.batch_get_secret_value(["s"]) == [{"Name": "s"}]


def test_describe_secret(wrapper, boto3_client):
    boto3_client.describe_secret.return_value = {"Name": "s"}
    assert wrapper.describe_secret("s") == {"Name": "s"}


def test_list_secrets(wrapper, boto3_client):
    boto3_client.list_secrets.return_value = {"SecretList": [{"Name": "s"}]}
    assert wrapper.list_secrets() == [{"Name": "s"}]


def test_list_secret_version_ids(wrapper, boto3_client):
    boto3_client.list_secret_version_ids.return_value = {"Versions": [{"VersionId": "v1"}]}
    assert wrapper.list_secret_version_ids("s") == [{"VersionId": "v1"}]


def test_update_secret_version_stage(wrapper, boto3_client):
    wrapper.update_secret_version_stage("s", "AWSCURRENT", "v2")
    boto3_client.update_secret_version_stage.assert_called_once_with(
        SecretId="s", VersionStage="AWSCURRENT", MoveToVersionId="v2"
    )


def test_delete_secret(wrapper, boto3_client):
    wrapper.delete_secret("s")
    boto3_client.delete_secret.assert_called_once_with(SecretId="s")


def test_delete_secret_force(wrapper, boto3_client):
    wrapper.delete_secret("s", force_delete=True)
    boto3_client.delete_secret.assert_called_once_with(SecretId="s", ForceDeleteWithoutRecovery=True)


def test_restore_secret(wrapper, boto3_client):
    wrapper.restore_secret("s")
    boto3_client.restore_secret.assert_called_once_with(SecretId="s")


def test_rotate_secret(wrapper, boto3_client):
    wrapper.rotate_secret("s")
    boto3_client.rotate_secret.assert_called_once_with(SecretId="s")


def test_get_random_password(wrapper, boto3_client):
    boto3_client.get_random_password.return_value = {"RandomPassword": "abc"}
    assert wrapper.get_random_password() == "abc"


def test_replicate_secret_to_regions(wrapper, boto3_client):
    boto3_client.replicate_secret_to_regions.return_value = {"ReplicationStatus": [{"Region": "us-west-2"}]}
    result = wrapper.replicate_secret_to_regions("s", ["us-west-2"])
    assert result == [{"Region": "us-west-2"}]
    boto3_client.replicate_secret_to_regions.assert_called_once_with(
        SecretId="s", AddReplicaRegions=[{"Region": "us-west-2"}]
    )


def test_put_resource_policy(wrapper, boto3_client):
    wrapper.put_resource_policy("s", {"Version": "2012-10-17"})
    kwargs = boto3_client.put_resource_policy.call_args.kwargs
    assert json.loads(kwargs["ResourcePolicy"]) == {"Version": "2012-10-17"}


def test_get_resource_policy(wrapper, boto3_client):
    boto3_client.get_resource_policy.return_value = {"ResourcePolicy": '{"Version": "2012-10-17"}'}
    assert wrapper.get_resource_policy("s") == {"Version": "2012-10-17"}


def test_delete_resource_policy(wrapper, boto3_client):
    wrapper.delete_resource_policy("s")
    boto3_client.delete_resource_policy.assert_called_once_with(SecretId="s")


def test_validate_resource_policy(wrapper, boto3_client):
    boto3_client.validate_resource_policy.return_value = {"PolicyValidationPassed": True}
    assert wrapper.validate_resource_policy({"x": 1}) == {"PolicyValidationPassed": True}


def test_tag_resource(wrapper, boto3_client):
    wrapper.tag_resource("s", {"k": "v"})
    boto3_client.tag_resource.assert_called_once_with(SecretId="s", Tags=[{"Key": "k", "Value": "v"}])


def test_untag_resource(wrapper, boto3_client):
    wrapper.untag_resource("s", ["k"])
    boto3_client.untag_resource.assert_called_once_with(SecretId="s", TagKeys=["k"])
