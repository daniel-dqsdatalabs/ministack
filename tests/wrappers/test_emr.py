import pytest

from wrappers.emr import EMRWrapper


@pytest.fixture
def wrapper(boto3_client):
    return EMRWrapper()


def test_run_job_flow(wrapper, boto3_client):
    boto3_client.run_job_flow.return_value = {"JobFlowId": "j-1"}
    assert wrapper.run_job_flow("c", {"InstanceCount": 1}) == "j-1"


def test_terminate_job_flow(wrapper, boto3_client):
    wrapper.terminate_job_flow("j-1")
    boto3_client.terminate_job_flows.assert_called_once_with(JobFlowIds=["j-1"])


def test_describe_cluster(wrapper, boto3_client):
    boto3_client.describe_cluster.return_value = {"Cluster": {"Id": "j-1"}}
    assert wrapper.describe_cluster("j-1") == {"Id": "j-1"}


def test_list_clusters(wrapper, boto3_client):
    boto3_client.list_clusters.return_value = {"Clusters": [{"Id": "j-1"}]}
    assert wrapper.list_clusters() == [{"Id": "j-1"}]


def test_modify_cluster(wrapper, boto3_client):
    wrapper.modify_cluster("j-1", 5)
    boto3_client.modify_cluster.assert_called_once_with(ClusterId="j-1", StepConcurrencyLevel=5)


def test_set_termination_protection(wrapper, boto3_client):
    wrapper.set_termination_protection("j-1", True)
    boto3_client.set_termination_protection.assert_called_once_with(JobFlowIds=["j-1"], TerminationProtected=True)


def test_set_visible_to_all_users(wrapper, boto3_client):
    wrapper.set_visible_to_all_users("j-1", True)
    boto3_client.set_visible_to_all_users.assert_called_once_with(JobFlowIds=["j-1"], VisibleToAllUsers=True)


def test_add_job_flow_steps(wrapper, boto3_client):
    boto3_client.add_job_flow_steps.return_value = {"StepIds": ["s-1"]}
    assert wrapper.add_job_flow_steps("j-1", [{"Name": "step"}]) == ["s-1"]


def test_cancel_steps(wrapper, boto3_client):
    boto3_client.cancel_steps.return_value = {"CancelStepsInfoList": [{"StepId": "s-1"}]}
    assert wrapper.cancel_steps("j-1", ["s-1"]) == [{"StepId": "s-1"}]


def test_describe_step(wrapper, boto3_client):
    boto3_client.describe_step.return_value = {"Step": {"Id": "s-1"}}
    assert wrapper.describe_step("j-1", "s-1") == {"Id": "s-1"}


def test_list_steps(wrapper, boto3_client):
    boto3_client.list_steps.return_value = {"Steps": [{"Id": "s-1"}]}
    assert wrapper.list_steps("j-1") == [{"Id": "s-1"}]


def test_list_bootstrap_actions(wrapper, boto3_client):
    boto3_client.list_bootstrap_actions.return_value = {"BootstrapActions": [{"Name": "b"}]}
    assert wrapper.list_bootstrap_actions("j-1") == [{"Name": "b"}]


def test_add_instance_fleet(wrapper, boto3_client):
    boto3_client.add_instance_fleet.return_value = {"InstanceFleetId": "if-1"}
    assert wrapper.add_instance_fleet("j-1", {"Name": "fleet"}) == "if-1"


def test_modify_instance_fleet(wrapper, boto3_client):
    wrapper.modify_instance_fleet("j-1", {"InstanceFleetId": "if-1"})
    boto3_client.modify_instance_fleet.assert_called_once()


def test_list_instance_fleets(wrapper, boto3_client):
    boto3_client.list_instance_fleets.return_value = {"InstanceFleets": [{"Id": "if-1"}]}
    assert wrapper.list_instance_fleets("j-1") == [{"Id": "if-1"}]


def test_add_instance_groups(wrapper, boto3_client):
    boto3_client.add_instance_groups.return_value = {"InstanceGroupIds": ["ig-1"]}
    assert wrapper.add_instance_groups("j-1", [{"Name": "g"}]) == ["ig-1"]


def test_modify_instance_groups(wrapper, boto3_client):
    wrapper.modify_instance_groups("j-1", [{"InstanceGroupId": "ig-1"}])
    boto3_client.modify_instance_groups.assert_called_once()


def test_list_instance_groups(wrapper, boto3_client):
    boto3_client.list_instance_groups.return_value = {"InstanceGroups": [{"Id": "ig-1"}]}
    assert wrapper.list_instance_groups("j-1") == [{"Id": "ig-1"}]


def test_add_tags(wrapper, boto3_client):
    wrapper.add_tags("j-1", {"k": "v"})
    boto3_client.add_tags.assert_called_once_with(ResourceId="j-1", Tags=[{"Key": "k", "Value": "v"}])


def test_remove_tags(wrapper, boto3_client):
    wrapper.remove_tags("j-1", ["k"])
    boto3_client.remove_tags.assert_called_once_with(ResourceId="j-1", TagKeys=["k"])


def test_get_block_public_access_configuration(wrapper, boto3_client):
    boto3_client.get_block_public_access_configuration.return_value = {"x": 1}
    assert wrapper.get_block_public_access_configuration() == {"x": 1}


def test_put_block_public_access_configuration(wrapper, boto3_client):
    wrapper.put_block_public_access_configuration({"BlockPublicSecurityGroupRules": True})
    boto3_client.put_block_public_access_configuration.assert_called_once_with(
        BlockPublicAccessConfiguration={"BlockPublicSecurityGroupRules": True}
    )
