import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EMRWrapper:
    """Wrapper for the basic operations of EMR on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("emr")

    def run_job_flow(
        self,
        name: str,
        instances: dict[str, Any],
        log_uri: str = "",
        release_label: str = "",
        applications: list[dict[str, Any]] | None = None,
        service_role: str = "",
        job_flow_role: str = "",
        visible_to_all_users: bool = True,
    ) -> str:
        """Launch a new EMR cluster (job flow) and return its cluster id."""

        kwargs: dict[str, Any] = {
            "Name": name,
            "Instances": instances,
            "VisibleToAllUsers": visible_to_all_users,
        }
        if log_uri:
            kwargs["LogUri"] = log_uri
        if release_label:
            kwargs["ReleaseLabel"] = release_label
        if applications:
            kwargs["Applications"] = applications
        if service_role:
            kwargs["ServiceRole"] = service_role
        if job_flow_role:
            kwargs["JobFlowRole"] = job_flow_role

        response = self._client.run_job_flow(**kwargs)
        cluster_id: str = response["JobFlowId"]
        logger.info(f"[ok] cluster launched: {name} -> {cluster_id}")
        return cluster_id

    def terminate_job_flow(self, cluster_id: str) -> None:
        """Terminate an EMR cluster by id."""

        self._client.terminate_job_flows(JobFlowIds=[cluster_id])
        logger.info(f"[ok] cluster terminated: {cluster_id}")

    def describe_cluster(self, cluster_id: str) -> dict[str, Any]:
        """Describe an EMR cluster by id."""

        response = self._client.describe_cluster(ClusterId=cluster_id)
        cluster: dict[str, Any] = response.get("Cluster", {})
        logger.info(f"[ok] cluster described: {cluster_id}")
        return cluster

    def list_clusters(self) -> list[dict[str, Any]]:
        """List all EMR clusters."""

        response = self._client.list_clusters()
        clusters: list[dict[str, Any]] = response.get("Clusters", [])
        logger.info(f"[ok] clusters listed ({len(clusters)} found)")
        return clusters

    def modify_cluster(self, cluster_id: str, step_concurrency_level: int) -> None:
        """Modify the step concurrency level of a cluster."""

        self._client.modify_cluster(ClusterId=cluster_id, StepConcurrencyLevel=step_concurrency_level)
        logger.info(f"[ok] cluster modified: {cluster_id} concurrency={step_concurrency_level}")

    def set_termination_protection(self, cluster_id: str, protected: bool) -> None:
        """Enable or disable termination protection on a cluster."""

        self._client.set_termination_protection(JobFlowIds=[cluster_id], TerminationProtected=protected)
        logger.info(f"[ok] termination protection: {cluster_id} -> {protected}")

    def set_visible_to_all_users(self, cluster_id: str, visible: bool) -> None:
        """Set whether a cluster is visible to all IAM users."""

        self._client.set_visible_to_all_users(JobFlowIds=[cluster_id], VisibleToAllUsers=visible)
        logger.info(f"[ok] visible to all users: {cluster_id} -> {visible}")

    def add_job_flow_steps(self, cluster_id: str, steps: list[dict[str, Any]]) -> list[str]:
        """Add steps to a running cluster and return the step ids."""

        response = self._client.add_job_flow_steps(JobFlowId=cluster_id, Steps=steps)
        step_ids: list[str] = response.get("StepIds", [])
        logger.info(f"[ok] steps added: {cluster_id} ({len(step_ids)} steps)")
        return step_ids

    def cancel_steps(self, cluster_id: str, step_ids: list[str]) -> list[dict[str, Any]]:
        """Cancel pending steps on a cluster."""

        response = self._client.cancel_steps(ClusterId=cluster_id, StepIds=step_ids)
        cancellations: list[dict[str, Any]] = response.get("CancelStepsInfoList", [])
        logger.info(f"[ok] steps cancelled: {cluster_id} ({len(step_ids)} requested)")
        return cancellations

    def describe_step(self, cluster_id: str, step_id: str) -> dict[str, Any]:
        """Describe a specific step within a cluster."""

        response = self._client.describe_step(ClusterId=cluster_id, StepId=step_id)
        step: dict[str, Any] = response.get("Step", {})
        logger.info(f"[ok] step described: {cluster_id}/{step_id}")
        return step

    def list_steps(self, cluster_id: str) -> list[dict[str, Any]]:
        """List steps for a cluster."""

        response = self._client.list_steps(ClusterId=cluster_id)
        steps: list[dict[str, Any]] = response.get("Steps", [])
        logger.info(f"[ok] steps listed: {cluster_id} ({len(steps)} found)")
        return steps

    def list_bootstrap_actions(self, cluster_id: str) -> list[dict[str, Any]]:
        """List bootstrap actions configured for a cluster."""

        response = self._client.list_bootstrap_actions(ClusterId=cluster_id)
        actions: list[dict[str, Any]] = response.get("BootstrapActions", [])
        logger.info(f"[ok] bootstrap actions listed: {cluster_id} ({len(actions)} found)")
        return actions

    def add_instance_fleet(self, cluster_id: str, instance_fleet_config: dict[str, Any]) -> str:
        """Add an instance fleet to a cluster."""

        response = self._client.add_instance_fleet(ClusterId=cluster_id, InstanceFleet=instance_fleet_config)
        fleet_id: str = response["InstanceFleetId"]
        logger.info(f"[ok] instance fleet added: {cluster_id} -> {fleet_id}")
        return fleet_id

    def modify_instance_fleet(self, cluster_id: str, instance_fleet: dict[str, Any]) -> None:
        """Modify an existing instance fleet."""

        self._client.modify_instance_fleet(ClusterId=cluster_id, InstanceFleet=instance_fleet)
        logger.info(f"[ok] instance fleet modified: {cluster_id}")

    def list_instance_fleets(self, cluster_id: str) -> list[dict[str, Any]]:
        """List instance fleets for a cluster."""

        response = self._client.list_instance_fleets(ClusterId=cluster_id)
        fleets: list[dict[str, Any]] = response.get("InstanceFleets", [])
        logger.info(f"[ok] instance fleets listed: {cluster_id} ({len(fleets)} found)")
        return fleets

    def add_instance_groups(self, cluster_id: str, instance_groups: list[dict[str, Any]]) -> list[str]:
        """Add instance groups to a cluster and return their ids."""

        response = self._client.add_instance_groups(JobFlowId=cluster_id, InstanceGroups=instance_groups)
        group_ids: list[str] = response.get("InstanceGroupIds", [])
        logger.info(f"[ok] instance groups added: {cluster_id} ({len(group_ids)} groups)")
        return group_ids

    def modify_instance_groups(self, cluster_id: str, instance_groups: list[dict[str, Any]]) -> None:
        """Modify existing instance groups."""

        self._client.modify_instance_groups(ClusterId=cluster_id, InstanceGroups=instance_groups)
        logger.info(f"[ok] instance groups modified: {cluster_id} ({len(instance_groups)} groups)")

    def list_instance_groups(self, cluster_id: str) -> list[dict[str, Any]]:
        """List instance groups for a cluster."""

        response = self._client.list_instance_groups(ClusterId=cluster_id)
        groups: list[dict[str, Any]] = response.get("InstanceGroups", [])
        logger.info(f"[ok] instance groups listed: {cluster_id} ({len(groups)} found)")
        return groups

    def add_tags(self, resource_id: str, tags: dict[str, str]) -> None:
        """Attach tags to an EMR resource."""

        self._client.add_tags(
            ResourceId=resource_id,
            Tags=[{"Key": k, "Value": v} for k, v in tags.items()],
        )
        logger.info(f"[ok] tags added: {resource_id} ({len(tags)} tags)")

    def remove_tags(self, resource_id: str, tag_keys: list[str]) -> None:
        """Remove tags from an EMR resource."""

        self._client.remove_tags(ResourceId=resource_id, TagKeys=tag_keys)
        logger.info(f"[ok] tags removed: {resource_id} ({len(tag_keys)} keys)")

    def get_block_public_access_configuration(self) -> dict[str, Any]:
        """Get the block public access configuration."""

        response: dict[str, Any] = self._client.get_block_public_access_configuration()
        logger.info("[ok] block public access configuration fetched")
        return response

    def put_block_public_access_configuration(self, configuration: dict[str, Any]) -> None:
        """Set the block public access configuration."""

        self._client.put_block_public_access_configuration(BlockPublicAccessConfiguration=configuration)
        logger.info("[ok] block public access configuration set")
