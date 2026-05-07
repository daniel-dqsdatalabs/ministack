import json
import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IAMWrapper:
    """Wrapper for the basic operations of IAM on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("iam")

    # --- Users ---

    def create_user(self, user_name: str) -> str:
        """Create an IAM user and return its ARN."""

        response = self._client.create_user(UserName=user_name)
        arn: str = response["User"]["Arn"]
        logger.info(f"[ok] user created: {user_name} -> {arn}")
        return arn

    def delete_user(self, user_name: str) -> None:
        """Delete an IAM user."""

        self._client.delete_user(UserName=user_name)
        logger.info(f"[ok] user deleted: {user_name}")

    def get_user(self, user_name: str) -> dict[str, Any]:
        """Get details about an IAM user."""

        response = self._client.get_user(UserName=user_name)
        user: dict[str, Any] = response.get("User", {})
        logger.info(f"[ok] user fetched: {user_name}")
        return user

    def list_users(self) -> list[dict[str, Any]]:
        """List all IAM users."""

        response = self._client.list_users()
        users: list[dict[str, Any]] = response.get("Users", [])
        logger.info(f"[ok] users listed ({len(users)} found)")
        return users

    # --- Access keys ---

    def create_access_key(self, user_name: str) -> dict[str, str]:
        """Create an access key for a user (returns AccessKeyId and SecretAccessKey)."""

        response = self._client.create_access_key(UserName=user_name)
        key: dict[str, str] = response.get("AccessKey", {})
        logger.info(f"[ok] access key created: {user_name} id={key.get('AccessKeyId')}")
        return key

    def delete_access_key(self, user_name: str, access_key_id: str) -> None:
        """Delete an access key for a user."""

        self._client.delete_access_key(UserName=user_name, AccessKeyId=access_key_id)
        logger.info(f"[ok] access key deleted: {user_name} id={access_key_id}")

    def list_access_keys(self, user_name: str) -> list[dict[str, Any]]:
        """List access keys for a user."""

        response = self._client.list_access_keys(UserName=user_name)
        keys: list[dict[str, Any]] = response.get("AccessKeyMetadata", [])
        logger.info(f"[ok] access keys listed: {user_name} ({len(keys)} found)")
        return keys

    # --- Groups ---

    def create_group(self, group_name: str) -> str:
        """Create an IAM group and return its ARN."""

        response = self._client.create_group(GroupName=group_name)
        arn: str = response["Group"]["Arn"]
        logger.info(f"[ok] group created: {group_name} -> {arn}")
        return arn

    def delete_group(self, group_name: str) -> None:
        """Delete an IAM group."""

        self._client.delete_group(GroupName=group_name)
        logger.info(f"[ok] group deleted: {group_name}")

    def get_group(self, group_name: str) -> dict[str, Any]:
        """Get an IAM group with its users."""

        response: dict[str, Any] = self._client.get_group(GroupName=group_name)
        logger.info(f"[ok] group fetched: {group_name}")
        return response

    def list_groups(self) -> list[dict[str, Any]]:
        """List all IAM groups."""

        response = self._client.list_groups()
        groups: list[dict[str, Any]] = response.get("Groups", [])
        logger.info(f"[ok] groups listed ({len(groups)} found)")
        return groups

    def list_groups_for_user(self, user_name: str) -> list[dict[str, Any]]:
        """List groups a user belongs to."""

        response = self._client.list_groups_for_user(UserName=user_name)
        groups: list[dict[str, Any]] = response.get("Groups", [])
        logger.info(f"[ok] groups for user listed: {user_name} ({len(groups)} found)")
        return groups

    def add_user_to_group(self, group_name: str, user_name: str) -> None:
        """Add a user to a group."""

        self._client.add_user_to_group(GroupName=group_name, UserName=user_name)
        logger.info(f"[ok] user added to group: {user_name} -> {group_name}")

    def remove_user_from_group(self, group_name: str, user_name: str) -> None:
        """Remove a user from a group."""

        self._client.remove_user_from_group(GroupName=group_name, UserName=user_name)
        logger.info(f"[ok] user removed from group: {user_name} <- {group_name}")

    # --- Roles ---

    def create_role(
        self, role_name: str, assume_role_policy_document: dict[str, Any]
    ) -> str:
        """Create an IAM role with a trust policy."""

        response = self._client.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(assume_role_policy_document),
        )
        arn: str = response["Role"]["Arn"]
        logger.info(f"[ok] role created: {role_name} -> {arn}")
        return arn

    def delete_role(self, role_name: str) -> None:
        """Delete an IAM role."""

        self._client.delete_role(RoleName=role_name)
        logger.info(f"[ok] role deleted: {role_name}")

    def get_role(self, role_name: str) -> dict[str, Any]:
        """Get details of an IAM role."""

        response = self._client.get_role(RoleName=role_name)
        role: dict[str, Any] = response.get("Role", {})
        logger.info(f"[ok] role fetched: {role_name}")
        return role

    def list_roles(self) -> list[dict[str, Any]]:
        """List all IAM roles."""

        response = self._client.list_roles()
        roles: list[dict[str, Any]] = response.get("Roles", [])
        logger.info(f"[ok] roles listed ({len(roles)} found)")
        return roles

    def update_role(self, role_name: str, description: str) -> None:
        """Update the description of a role."""

        self._client.update_role(RoleName=role_name, Description=description)
        logger.info(f"[ok] role updated: {role_name}")

    def update_assume_role_policy(
        self, role_name: str, policy_document: dict[str, Any]
    ) -> None:
        """Update the trust policy of a role."""

        self._client.update_assume_role_policy(
            RoleName=role_name, PolicyDocument=json.dumps(policy_document)
        )
        logger.info(f"[ok] assume role policy updated: {role_name}")

    def create_service_linked_role(self, aws_service_name: str) -> str:
        """Create a service-linked role and return its ARN."""

        response = self._client.create_service_linked_role(AWSServiceName=aws_service_name)
        arn: str = response["Role"]["Arn"]
        logger.info(f"[ok] service-linked role created: {aws_service_name} -> {arn}")
        return arn

    def delete_service_linked_role(self, role_name: str) -> str:
        """Delete a service-linked role and return the deletion task id."""

        response = self._client.delete_service_linked_role(RoleName=role_name)
        task_id: str = response["DeletionTaskId"]
        logger.info(f"[ok] service-linked role deletion started: {role_name} task={task_id}")
        return task_id

    def get_service_linked_role_deletion_status(self, deletion_task_id: str) -> dict[str, Any]:
        """Get the status of a service-linked role deletion."""

        response: dict[str, Any] = self._client.get_service_linked_role_deletion_status(
            DeletionTaskId=deletion_task_id
        )
        logger.info(f"[ok] deletion status fetched: task={deletion_task_id}")
        return response

    # --- Inline policies (role/user) ---

    def put_role_policy(
        self, role_name: str, policy_name: str, policy_document: dict[str, Any]
    ) -> None:
        """Attach an inline policy to a role."""

        self._client.put_role_policy(
            RoleName=role_name,
            PolicyName=policy_name,
            PolicyDocument=json.dumps(policy_document),
        )
        logger.info(f"[ok] inline role policy set: {role_name}/{policy_name}")

    def get_role_policy(self, role_name: str, policy_name: str) -> dict[str, Any]:
        """Get an inline role policy."""

        response: dict[str, Any] = self._client.get_role_policy(
            RoleName=role_name, PolicyName=policy_name
        )
        logger.info(f"[ok] inline role policy fetched: {role_name}/{policy_name}")
        return response

    def delete_role_policy(self, role_name: str, policy_name: str) -> None:
        """Delete an inline role policy."""

        self._client.delete_role_policy(RoleName=role_name, PolicyName=policy_name)
        logger.info(f"[ok] inline role policy deleted: {role_name}/{policy_name}")

    def list_role_policies(self, role_name: str) -> list[str]:
        """List inline policy names attached to a role."""

        response = self._client.list_role_policies(RoleName=role_name)
        names: list[str] = response.get("PolicyNames", [])
        logger.info(f"[ok] inline role policies listed: {role_name} ({len(names)} found)")
        return names

    def put_user_policy(
        self, user_name: str, policy_name: str, policy_document: dict[str, Any]
    ) -> None:
        """Attach an inline policy to a user."""

        self._client.put_user_policy(
            UserName=user_name,
            PolicyName=policy_name,
            PolicyDocument=json.dumps(policy_document),
        )
        logger.info(f"[ok] inline user policy set: {user_name}/{policy_name}")

    def get_user_policy(self, user_name: str, policy_name: str) -> dict[str, Any]:
        """Get an inline user policy."""

        response: dict[str, Any] = self._client.get_user_policy(
            UserName=user_name, PolicyName=policy_name
        )
        logger.info(f"[ok] inline user policy fetched: {user_name}/{policy_name}")
        return response

    def delete_user_policy(self, user_name: str, policy_name: str) -> None:
        """Delete an inline user policy."""

        self._client.delete_user_policy(UserName=user_name, PolicyName=policy_name)
        logger.info(f"[ok] inline user policy deleted: {user_name}/{policy_name}")

    def list_user_policies(self, user_name: str) -> list[str]:
        """List inline policy names attached to a user."""

        response = self._client.list_user_policies(UserName=user_name)
        names: list[str] = response.get("PolicyNames", [])
        logger.info(f"[ok] inline user policies listed: {user_name} ({len(names)} found)")
        return names

    # --- Managed policies ---

    def create_policy(self, policy_name: str, policy_document: dict[str, Any]) -> str:
        """Create a managed policy and return its ARN."""

        response = self._client.create_policy(
            PolicyName=policy_name, PolicyDocument=json.dumps(policy_document)
        )
        arn: str = response["Policy"]["Arn"]
        logger.info(f"[ok] policy created: {policy_name} -> {arn}")
        return arn

    def delete_policy(self, policy_arn: str) -> None:
        """Delete a managed policy."""

        self._client.delete_policy(PolicyArn=policy_arn)
        logger.info(f"[ok] policy deleted: {policy_arn}")

    def get_policy(self, policy_arn: str) -> dict[str, Any]:
        """Get a managed policy."""

        response = self._client.get_policy(PolicyArn=policy_arn)
        policy: dict[str, Any] = response.get("Policy", {})
        logger.info(f"[ok] policy fetched: {policy_arn}")
        return policy

    def list_policies(self) -> list[dict[str, Any]]:
        """List managed policies."""

        response = self._client.list_policies()
        policies: list[dict[str, Any]] = response.get("Policies", [])
        logger.info(f"[ok] policies listed ({len(policies)} found)")
        return policies

    def create_policy_version(
        self,
        policy_arn: str,
        policy_document: dict[str, Any],
        set_as_default: bool = True,
    ) -> str:
        """Create a new version of a managed policy."""

        response = self._client.create_policy_version(
            PolicyArn=policy_arn,
            PolicyDocument=json.dumps(policy_document),
            SetAsDefault=set_as_default,
        )
        version_id: str = response["PolicyVersion"]["VersionId"]
        logger.info(f"[ok] policy version created: {policy_arn} -> {version_id}")
        return version_id

    def delete_policy_version(self, policy_arn: str, version_id: str) -> None:
        """Delete a version of a managed policy."""

        self._client.delete_policy_version(PolicyArn=policy_arn, VersionId=version_id)
        logger.info(f"[ok] policy version deleted: {policy_arn} v={version_id}")

    def get_policy_version(self, policy_arn: str, version_id: str) -> dict[str, Any]:
        """Get a specific version of a managed policy."""

        response = self._client.get_policy_version(PolicyArn=policy_arn, VersionId=version_id)
        version: dict[str, Any] = response.get("PolicyVersion", {})
        logger.info(f"[ok] policy version fetched: {policy_arn} v={version_id}")
        return version

    def list_policy_versions(self, policy_arn: str) -> list[dict[str, Any]]:
        """List versions of a managed policy."""

        response = self._client.list_policy_versions(PolicyArn=policy_arn)
        versions: list[dict[str, Any]] = response.get("Versions", [])
        logger.info(f"[ok] policy versions listed: {policy_arn} ({len(versions)} found)")
        return versions

    def list_entities_for_policy(self, policy_arn: str) -> dict[str, Any]:
        """List users, groups and roles attached to a policy."""

        response: dict[str, Any] = self._client.list_entities_for_policy(PolicyArn=policy_arn)
        logger.info(f"[ok] entities for policy listed: {policy_arn}")
        return response

    # --- Policy attachments ---

    def attach_role_policy(self, role_name: str, policy_arn: str) -> None:
        """Attach a managed policy to a role."""

        self._client.attach_role_policy(RoleName=role_name, PolicyArn=policy_arn)
        logger.info(f"[ok] policy attached to role: {role_name} <- {policy_arn}")

    def detach_role_policy(self, role_name: str, policy_arn: str) -> None:
        """Detach a managed policy from a role."""

        self._client.detach_role_policy(RoleName=role_name, PolicyArn=policy_arn)
        logger.info(f"[ok] policy detached from role: {role_name} <- {policy_arn}")

    def list_attached_role_policies(self, role_name: str) -> list[dict[str, Any]]:
        """List managed policies attached to a role."""

        response = self._client.list_attached_role_policies(RoleName=role_name)
        policies: list[dict[str, Any]] = response.get("AttachedPolicies", [])
        logger.info(f"[ok] attached role policies listed: {role_name} ({len(policies)} found)")
        return policies

    def attach_user_policy(self, user_name: str, policy_arn: str) -> None:
        """Attach a managed policy to a user."""

        self._client.attach_user_policy(UserName=user_name, PolicyArn=policy_arn)
        logger.info(f"[ok] policy attached to user: {user_name} <- {policy_arn}")

    def detach_user_policy(self, user_name: str, policy_arn: str) -> None:
        """Detach a managed policy from a user."""

        self._client.detach_user_policy(UserName=user_name, PolicyArn=policy_arn)
        logger.info(f"[ok] policy detached from user: {user_name} <- {policy_arn}")

    def list_attached_user_policies(self, user_name: str) -> list[dict[str, Any]]:
        """List managed policies attached to a user."""

        response = self._client.list_attached_user_policies(UserName=user_name)
        policies: list[dict[str, Any]] = response.get("AttachedPolicies", [])
        logger.info(f"[ok] attached user policies listed: {user_name} ({len(policies)} found)")
        return policies

    # --- Instance profiles ---

    def create_instance_profile(self, instance_profile_name: str) -> str:
        """Create an instance profile and return its ARN."""

        response = self._client.create_instance_profile(
            InstanceProfileName=instance_profile_name
        )
        arn: str = response["InstanceProfile"]["Arn"]
        logger.info(f"[ok] instance profile created: {instance_profile_name} -> {arn}")
        return arn

    def delete_instance_profile(self, instance_profile_name: str) -> None:
        """Delete an instance profile."""

        self._client.delete_instance_profile(InstanceProfileName=instance_profile_name)
        logger.info(f"[ok] instance profile deleted: {instance_profile_name}")

    def get_instance_profile(self, instance_profile_name: str) -> dict[str, Any]:
        """Get an instance profile."""

        response = self._client.get_instance_profile(InstanceProfileName=instance_profile_name)
        profile: dict[str, Any] = response.get("InstanceProfile", {})
        logger.info(f"[ok] instance profile fetched: {instance_profile_name}")
        return profile

    def list_instance_profiles(self) -> list[dict[str, Any]]:
        """List all instance profiles."""

        response = self._client.list_instance_profiles()
        profiles: list[dict[str, Any]] = response.get("InstanceProfiles", [])
        logger.info(f"[ok] instance profiles listed ({len(profiles)} found)")
        return profiles

    def list_instance_profiles_for_role(self, role_name: str) -> list[dict[str, Any]]:
        """List instance profiles associated with a role."""

        response = self._client.list_instance_profiles_for_role(RoleName=role_name)
        profiles: list[dict[str, Any]] = response.get("InstanceProfiles", [])
        logger.info(f"[ok] instance profiles for role listed: {role_name} ({len(profiles)} found)")
        return profiles

    def add_role_to_instance_profile(
        self, instance_profile_name: str, role_name: str
    ) -> None:
        """Attach a role to an instance profile."""

        self._client.add_role_to_instance_profile(
            InstanceProfileName=instance_profile_name, RoleName=role_name
        )
        logger.info(f"[ok] role added to instance profile: {role_name} -> {instance_profile_name}")

    def remove_role_from_instance_profile(
        self, instance_profile_name: str, role_name: str
    ) -> None:
        """Remove a role from an instance profile."""

        self._client.remove_role_from_instance_profile(
            InstanceProfileName=instance_profile_name, RoleName=role_name
        )
        logger.info(
            f"[ok] role removed from instance profile: {role_name} <- {instance_profile_name}"
        )

    # --- OIDC providers ---

    def create_open_id_connect_provider(
        self, url: str, client_ids: list[str], thumbprint_list: list[str]
    ) -> str:
        """Create an OpenID Connect provider and return its ARN."""

        response = self._client.create_open_id_connect_provider(
            Url=url,
            ClientIDList=client_ids,
            ThumbprintList=thumbprint_list,
        )
        arn: str = response["OpenIDConnectProviderArn"]
        logger.info(f"[ok] OIDC provider created: {url} -> {arn}")
        return arn

    def delete_open_id_connect_provider(self, provider_arn: str) -> None:
        """Delete an OpenID Connect provider."""

        self._client.delete_open_id_connect_provider(OpenIDConnectProviderArn=provider_arn)
        logger.info(f"[ok] OIDC provider deleted: {provider_arn}")

    def get_open_id_connect_provider(self, provider_arn: str) -> dict[str, Any]:
        """Get an OpenID Connect provider."""

        response: dict[str, Any] = self._client.get_open_id_connect_provider(
            OpenIDConnectProviderArn=provider_arn
        )
        logger.info(f"[ok] OIDC provider fetched: {provider_arn}")
        return response

    # --- Tags ---

    def tag_user(self, user_name: str, tags: dict[str, str]) -> None:
        """Attach tags to a user."""

        self._client.tag_user(
            UserName=user_name, Tags=[{"Key": k, "Value": v} for k, v in tags.items()]
        )
        logger.info(f"[ok] user tagged: {user_name} ({len(tags)} tags)")

    def untag_user(self, user_name: str, tag_keys: list[str]) -> None:
        """Remove tags from a user."""

        self._client.untag_user(UserName=user_name, TagKeys=tag_keys)
        logger.info(f"[ok] user untagged: {user_name} ({len(tag_keys)} keys)")

    def list_user_tags(self, user_name: str) -> list[dict[str, str]]:
        """List tags attached to a user."""

        response = self._client.list_user_tags(UserName=user_name)
        tags: list[dict[str, str]] = response.get("Tags", [])
        logger.info(f"[ok] user tags listed: {user_name} ({len(tags)} found)")
        return tags

    def tag_role(self, role_name: str, tags: dict[str, str]) -> None:
        """Attach tags to a role."""

        self._client.tag_role(
            RoleName=role_name, Tags=[{"Key": k, "Value": v} for k, v in tags.items()]
        )
        logger.info(f"[ok] role tagged: {role_name} ({len(tags)} tags)")

    def untag_role(self, role_name: str, tag_keys: list[str]) -> None:
        """Remove tags from a role."""

        self._client.untag_role(RoleName=role_name, TagKeys=tag_keys)
        logger.info(f"[ok] role untagged: {role_name} ({len(tag_keys)} keys)")

    def list_role_tags(self, role_name: str) -> list[dict[str, str]]:
        """List tags attached to a role."""

        response = self._client.list_role_tags(RoleName=role_name)
        tags: list[dict[str, str]] = response.get("Tags", [])
        logger.info(f"[ok] role tags listed: {role_name} ({len(tags)} found)")
        return tags

    def tag_policy(self, policy_arn: str, tags: dict[str, str]) -> None:
        """Attach tags to a managed policy."""

        self._client.tag_policy(
            PolicyArn=policy_arn, Tags=[{"Key": k, "Value": v} for k, v in tags.items()]
        )
        logger.info(f"[ok] policy tagged: {policy_arn} ({len(tags)} tags)")

    def untag_policy(self, policy_arn: str, tag_keys: list[str]) -> None:
        """Remove tags from a managed policy."""

        self._client.untag_policy(PolicyArn=policy_arn, TagKeys=tag_keys)
        logger.info(f"[ok] policy untagged: {policy_arn} ({len(tag_keys)} keys)")

    def list_policy_tags(self, policy_arn: str) -> list[dict[str, str]]:
        """List tags attached to a managed policy."""

        response = self._client.list_policy_tags(PolicyArn=policy_arn)
        tags: list[dict[str, str]] = response.get("Tags", [])
        logger.info(f"[ok] policy tags listed: {policy_arn} ({len(tags)} found)")
        return tags

    # --- Simulation ---

    def simulate_custom_policy(
        self,
        policy_input_list: list[dict[str, Any]],
        action_names: list[str],
    ) -> list[dict[str, Any]]:
        """Simulate IAM permissions against a custom policy set."""

        response = self._client.simulate_custom_policy(
            PolicyInputList=[json.dumps(p) for p in policy_input_list],
            ActionNames=action_names,
        )
        results: list[dict[str, Any]] = response.get("EvaluationResults", [])
        logger.info(f"[ok] custom policy simulated ({len(results)} results)")
        return results

    def simulate_principal_policy(
        self, policy_source_arn: str, action_names: list[str]
    ) -> list[dict[str, Any]]:
        """Simulate IAM permissions for a principal."""

        response = self._client.simulate_principal_policy(
            PolicySourceArn=policy_source_arn, ActionNames=action_names
        )
        results: list[dict[str, Any]] = response.get("EvaluationResults", [])
        logger.info(f"[ok] principal policy simulated: {policy_source_arn} ({len(results)} results)")
        return results
