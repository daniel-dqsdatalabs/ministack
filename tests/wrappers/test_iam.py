import json

import pytest

from wrappers.iam import IAMWrapper


@pytest.fixture
def wrapper(boto3_client):
    return IAMWrapper()


# Users


def test_create_user(wrapper, boto3_client):
    boto3_client.create_user.return_value = {"User": {"Arn": "arn:user"}}
    assert wrapper.create_user("u") == "arn:user"


def test_delete_user(wrapper, boto3_client):
    wrapper.delete_user("u")
    boto3_client.delete_user.assert_called_once_with(UserName="u")


def test_get_user(wrapper, boto3_client):
    boto3_client.get_user.return_value = {"User": {"UserName": "u"}}
    assert wrapper.get_user("u") == {"UserName": "u"}


def test_list_users(wrapper, boto3_client):
    boto3_client.list_users.return_value = {"Users": [{"UserName": "u"}]}
    assert wrapper.list_users() == [{"UserName": "u"}]


# Access keys


def test_create_access_key(wrapper, boto3_client):
    boto3_client.create_access_key.return_value = {"AccessKey": {"AccessKeyId": "AKID"}}
    assert wrapper.create_access_key("u") == {"AccessKeyId": "AKID"}


def test_delete_access_key(wrapper, boto3_client):
    wrapper.delete_access_key("u", "AKID")
    boto3_client.delete_access_key.assert_called_once_with(UserName="u", AccessKeyId="AKID")


def test_list_access_keys(wrapper, boto3_client):
    boto3_client.list_access_keys.return_value = {"AccessKeyMetadata": [{"AccessKeyId": "AKID"}]}
    assert wrapper.list_access_keys("u") == [{"AccessKeyId": "AKID"}]


# Groups


def test_create_group(wrapper, boto3_client):
    boto3_client.create_group.return_value = {"Group": {"Arn": "arn:g"}}
    assert wrapper.create_group("g") == "arn:g"


def test_delete_group(wrapper, boto3_client):
    wrapper.delete_group("g")
    boto3_client.delete_group.assert_called_once_with(GroupName="g")


def test_get_group(wrapper, boto3_client):
    boto3_client.get_group.return_value = {"Group": {"GroupName": "g"}}
    assert wrapper.get_group("g") == {"Group": {"GroupName": "g"}}


def test_list_groups(wrapper, boto3_client):
    boto3_client.list_groups.return_value = {"Groups": [{"GroupName": "g"}]}
    assert wrapper.list_groups() == [{"GroupName": "g"}]


def test_list_groups_for_user(wrapper, boto3_client):
    boto3_client.list_groups_for_user.return_value = {"Groups": [{"GroupName": "g"}]}
    assert wrapper.list_groups_for_user("u") == [{"GroupName": "g"}]


def test_add_user_to_group(wrapper, boto3_client):
    wrapper.add_user_to_group("g", "u")
    boto3_client.add_user_to_group.assert_called_once_with(GroupName="g", UserName="u")


def test_remove_user_from_group(wrapper, boto3_client):
    wrapper.remove_user_from_group("g", "u")
    boto3_client.remove_user_from_group.assert_called_once_with(GroupName="g", UserName="u")


# Roles


def test_create_role(wrapper, boto3_client):
    boto3_client.create_role.return_value = {"Role": {"Arn": "arn:r"}}
    assert wrapper.create_role("r", {"Version": "2012-10-17"}) == "arn:r"
    kwargs = boto3_client.create_role.call_args.kwargs
    assert json.loads(kwargs["AssumeRolePolicyDocument"]) == {"Version": "2012-10-17"}


def test_delete_role(wrapper, boto3_client):
    wrapper.delete_role("r")
    boto3_client.delete_role.assert_called_once_with(RoleName="r")


def test_get_role(wrapper, boto3_client):
    boto3_client.get_role.return_value = {"Role": {"RoleName": "r"}}
    assert wrapper.get_role("r") == {"RoleName": "r"}


def test_list_roles(wrapper, boto3_client):
    boto3_client.list_roles.return_value = {"Roles": [{"RoleName": "r"}]}
    assert wrapper.list_roles() == [{"RoleName": "r"}]


def test_update_role(wrapper, boto3_client):
    wrapper.update_role("r", "desc")
    boto3_client.update_role.assert_called_once_with(RoleName="r", Description="desc")


def test_update_assume_role_policy(wrapper, boto3_client):
    wrapper.update_assume_role_policy("r", {"x": 1})
    kwargs = boto3_client.update_assume_role_policy.call_args.kwargs
    assert json.loads(kwargs["PolicyDocument"]) == {"x": 1}


def test_create_service_linked_role(wrapper, boto3_client):
    boto3_client.create_service_linked_role.return_value = {"Role": {"Arn": "arn:slr"}}
    assert wrapper.create_service_linked_role("ec2.amazonaws.com") == "arn:slr"


def test_delete_service_linked_role(wrapper, boto3_client):
    boto3_client.delete_service_linked_role.return_value = {"DeletionTaskId": "task1"}
    assert wrapper.delete_service_linked_role("r") == "task1"


def test_get_service_linked_role_deletion_status(wrapper, boto3_client):
    boto3_client.get_service_linked_role_deletion_status.return_value = {"Status": "SUCCEEDED"}
    assert wrapper.get_service_linked_role_deletion_status("task1") == {"Status": "SUCCEEDED"}


# Inline role policies


def test_put_role_policy(wrapper, boto3_client):
    wrapper.put_role_policy("r", "p", {"x": 1})
    kwargs = boto3_client.put_role_policy.call_args.kwargs
    assert kwargs["RoleName"] == "r"
    assert json.loads(kwargs["PolicyDocument"]) == {"x": 1}


def test_get_role_policy(wrapper, boto3_client):
    boto3_client.get_role_policy.return_value = {"PolicyName": "p"}
    assert wrapper.get_role_policy("r", "p") == {"PolicyName": "p"}


def test_delete_role_policy(wrapper, boto3_client):
    wrapper.delete_role_policy("r", "p")
    boto3_client.delete_role_policy.assert_called_once_with(RoleName="r", PolicyName="p")


def test_list_role_policies(wrapper, boto3_client):
    boto3_client.list_role_policies.return_value = {"PolicyNames": ["p1"]}
    assert wrapper.list_role_policies("r") == ["p1"]


# Inline user policies


def test_put_user_policy(wrapper, boto3_client):
    wrapper.put_user_policy("u", "p", {"x": 1})
    kwargs = boto3_client.put_user_policy.call_args.kwargs
    assert json.loads(kwargs["PolicyDocument"]) == {"x": 1}


def test_get_user_policy(wrapper, boto3_client):
    boto3_client.get_user_policy.return_value = {"PolicyName": "p"}
    assert wrapper.get_user_policy("u", "p") == {"PolicyName": "p"}


def test_delete_user_policy(wrapper, boto3_client):
    wrapper.delete_user_policy("u", "p")
    boto3_client.delete_user_policy.assert_called_once_with(UserName="u", PolicyName="p")


def test_list_user_policies(wrapper, boto3_client):
    boto3_client.list_user_policies.return_value = {"PolicyNames": ["p1"]}
    assert wrapper.list_user_policies("u") == ["p1"]


# Managed policies


def test_create_policy(wrapper, boto3_client):
    boto3_client.create_policy.return_value = {"Policy": {"Arn": "arn:p"}}
    assert wrapper.create_policy("p", {"x": 1}) == "arn:p"


def test_delete_policy(wrapper, boto3_client):
    wrapper.delete_policy("arn:p")
    boto3_client.delete_policy.assert_called_once_with(PolicyArn="arn:p")


def test_get_policy(wrapper, boto3_client):
    boto3_client.get_policy.return_value = {"Policy": {"PolicyName": "p"}}
    assert wrapper.get_policy("arn:p") == {"PolicyName": "p"}


def test_list_policies(wrapper, boto3_client):
    boto3_client.list_policies.return_value = {"Policies": [{"PolicyName": "p"}]}
    assert wrapper.list_policies() == [{"PolicyName": "p"}]


def test_create_policy_version(wrapper, boto3_client):
    boto3_client.create_policy_version.return_value = {"PolicyVersion": {"VersionId": "v1"}}
    assert wrapper.create_policy_version("arn:p", {"x": 1}) == "v1"


def test_delete_policy_version(wrapper, boto3_client):
    wrapper.delete_policy_version("arn:p", "v1")
    boto3_client.delete_policy_version.assert_called_once_with(PolicyArn="arn:p", VersionId="v1")


def test_get_policy_version(wrapper, boto3_client):
    boto3_client.get_policy_version.return_value = {"PolicyVersion": {"VersionId": "v1"}}
    assert wrapper.get_policy_version("arn:p", "v1") == {"VersionId": "v1"}


def test_list_policy_versions(wrapper, boto3_client):
    boto3_client.list_policy_versions.return_value = {"Versions": [{"VersionId": "v1"}]}
    assert wrapper.list_policy_versions("arn:p") == [{"VersionId": "v1"}]


def test_list_entities_for_policy(wrapper, boto3_client):
    boto3_client.list_entities_for_policy.return_value = {"PolicyRoles": []}
    assert wrapper.list_entities_for_policy("arn:p") == {"PolicyRoles": []}


# Attachments


def test_attach_role_policy(wrapper, boto3_client):
    wrapper.attach_role_policy("r", "arn:p")
    boto3_client.attach_role_policy.assert_called_once_with(RoleName="r", PolicyArn="arn:p")


def test_detach_role_policy(wrapper, boto3_client):
    wrapper.detach_role_policy("r", "arn:p")
    boto3_client.detach_role_policy.assert_called_once_with(RoleName="r", PolicyArn="arn:p")


def test_list_attached_role_policies(wrapper, boto3_client):
    boto3_client.list_attached_role_policies.return_value = {"AttachedPolicies": [{"PolicyName": "p"}]}
    assert wrapper.list_attached_role_policies("r") == [{"PolicyName": "p"}]


def test_attach_user_policy(wrapper, boto3_client):
    wrapper.attach_user_policy("u", "arn:p")
    boto3_client.attach_user_policy.assert_called_once_with(UserName="u", PolicyArn="arn:p")


def test_detach_user_policy(wrapper, boto3_client):
    wrapper.detach_user_policy("u", "arn:p")
    boto3_client.detach_user_policy.assert_called_once_with(UserName="u", PolicyArn="arn:p")


def test_list_attached_user_policies(wrapper, boto3_client):
    boto3_client.list_attached_user_policies.return_value = {"AttachedPolicies": [{"PolicyName": "p"}]}
    assert wrapper.list_attached_user_policies("u") == [{"PolicyName": "p"}]


# Instance profiles


def test_create_instance_profile(wrapper, boto3_client):
    boto3_client.create_instance_profile.return_value = {"InstanceProfile": {"Arn": "arn:ip"}}
    assert wrapper.create_instance_profile("ip") == "arn:ip"


def test_delete_instance_profile(wrapper, boto3_client):
    wrapper.delete_instance_profile("ip")
    boto3_client.delete_instance_profile.assert_called_once_with(InstanceProfileName="ip")


def test_get_instance_profile(wrapper, boto3_client):
    boto3_client.get_instance_profile.return_value = {"InstanceProfile": {"Name": "ip"}}
    assert wrapper.get_instance_profile("ip") == {"Name": "ip"}


def test_list_instance_profiles(wrapper, boto3_client):
    boto3_client.list_instance_profiles.return_value = {"InstanceProfiles": [{"Name": "ip"}]}
    assert wrapper.list_instance_profiles() == [{"Name": "ip"}]


def test_list_instance_profiles_for_role(wrapper, boto3_client):
    boto3_client.list_instance_profiles_for_role.return_value = {"InstanceProfiles": [{"Name": "ip"}]}
    assert wrapper.list_instance_profiles_for_role("r") == [{"Name": "ip"}]


def test_add_role_to_instance_profile(wrapper, boto3_client):
    wrapper.add_role_to_instance_profile("ip", "r")
    boto3_client.add_role_to_instance_profile.assert_called_once_with(InstanceProfileName="ip", RoleName="r")


def test_remove_role_from_instance_profile(wrapper, boto3_client):
    wrapper.remove_role_from_instance_profile("ip", "r")
    boto3_client.remove_role_from_instance_profile.assert_called_once_with(InstanceProfileName="ip", RoleName="r")


# OIDC


def test_create_open_id_connect_provider(wrapper, boto3_client):
    boto3_client.create_open_id_connect_provider.return_value = {"OpenIDConnectProviderArn": "arn:o"}
    assert wrapper.create_open_id_connect_provider("https://x", ["c"], ["t"]) == "arn:o"


def test_delete_open_id_connect_provider(wrapper, boto3_client):
    wrapper.delete_open_id_connect_provider("arn:o")
    boto3_client.delete_open_id_connect_provider.assert_called_once_with(OpenIDConnectProviderArn="arn:o")


def test_get_open_id_connect_provider(wrapper, boto3_client):
    boto3_client.get_open_id_connect_provider.return_value = {"Url": "https://x"}
    assert wrapper.get_open_id_connect_provider("arn:o") == {"Url": "https://x"}


# Tags


def test_tag_user(wrapper, boto3_client):
    wrapper.tag_user("u", {"k": "v"})
    boto3_client.tag_user.assert_called_once_with(UserName="u", Tags=[{"Key": "k", "Value": "v"}])


def test_untag_user(wrapper, boto3_client):
    wrapper.untag_user("u", ["k"])
    boto3_client.untag_user.assert_called_once_with(UserName="u", TagKeys=["k"])


def test_list_user_tags(wrapper, boto3_client):
    boto3_client.list_user_tags.return_value = {"Tags": [{"Key": "k", "Value": "v"}]}
    assert wrapper.list_user_tags("u") == [{"Key": "k", "Value": "v"}]


def test_tag_role(wrapper, boto3_client):
    wrapper.tag_role("r", {"k": "v"})
    boto3_client.tag_role.assert_called_once_with(RoleName="r", Tags=[{"Key": "k", "Value": "v"}])


def test_untag_role(wrapper, boto3_client):
    wrapper.untag_role("r", ["k"])
    boto3_client.untag_role.assert_called_once_with(RoleName="r", TagKeys=["k"])


def test_list_role_tags(wrapper, boto3_client):
    boto3_client.list_role_tags.return_value = {"Tags": [{"Key": "k", "Value": "v"}]}
    assert wrapper.list_role_tags("r") == [{"Key": "k", "Value": "v"}]


def test_tag_policy(wrapper, boto3_client):
    wrapper.tag_policy("arn:p", {"k": "v"})
    boto3_client.tag_policy.assert_called_once_with(PolicyArn="arn:p", Tags=[{"Key": "k", "Value": "v"}])


def test_untag_policy(wrapper, boto3_client):
    wrapper.untag_policy("arn:p", ["k"])
    boto3_client.untag_policy.assert_called_once_with(PolicyArn="arn:p", TagKeys=["k"])


def test_list_policy_tags(wrapper, boto3_client):
    boto3_client.list_policy_tags.return_value = {"Tags": [{"Key": "k", "Value": "v"}]}
    assert wrapper.list_policy_tags("arn:p") == [{"Key": "k", "Value": "v"}]


# Simulation


def test_simulate_custom_policy(wrapper, boto3_client):
    boto3_client.simulate_custom_policy.return_value = {"EvaluationResults": [{"EvalDecision": "allowed"}]}
    result = wrapper.simulate_custom_policy([{"x": 1}], ["s3:GetObject"])
    assert result == [{"EvalDecision": "allowed"}]


def test_simulate_principal_policy(wrapper, boto3_client):
    boto3_client.simulate_principal_policy.return_value = {"EvaluationResults": [{"EvalDecision": "allowed"}]}
    assert wrapper.simulate_principal_policy("arn:r", ["s3:GetObject"]) == [{"EvalDecision": "allowed"}]
