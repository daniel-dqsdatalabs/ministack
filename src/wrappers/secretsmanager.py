import json
import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SecretsManagerWrapper:
    """Wrapper for the basic operations of Secrets Manager on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("secretsmanager")

    def create_secret(
        self,
        name: str,
        secret_value: str | dict[str, Any],
        description: str = "",
    ) -> str:
        """Create a new secret and return its ARN."""

        kwargs: dict[str, Any] = {
            "Name": name,
            "SecretString": json.dumps(secret_value)
            if isinstance(secret_value, dict)
            else secret_value,
        }
        if description:
            kwargs["Description"] = description
        response = self._client.create_secret(**kwargs)
        arn: str = response["ARN"]
        logger.info(f"[ok] secret created: {name} -> {arn}")
        return arn

    def update_secret(
        self,
        secret_id: str,
        secret_value: str | dict[str, Any],
        description: str = "",
    ) -> None:
        """Update a secret's value and optionally its description."""

        kwargs: dict[str, Any] = {
            "SecretId": secret_id,
            "SecretString": json.dumps(secret_value)
            if isinstance(secret_value, dict)
            else secret_value,
        }
        if description:
            kwargs["Description"] = description
        self._client.update_secret(**kwargs)
        logger.info(f"[ok] secret updated: {secret_id}")

    def put_secret_value(
        self, secret_id: str, secret_value: str | dict[str, Any]
    ) -> str:
        """Store a new version of a secret's value and return the version id."""

        response = self._client.put_secret_value(
            SecretId=secret_id,
            SecretString=json.dumps(secret_value)
            if isinstance(secret_value, dict)
            else secret_value,
        )
        version_id: str = response["VersionId"]
        logger.info(f"[ok] secret value put: {secret_id} v={version_id}")
        return version_id

    def get_secret_value(self, secret_id: str) -> str:
        """Get the current secret value as a string."""

        response = self._client.get_secret_value(SecretId=secret_id)
        value: str = response.get("SecretString", "")
        logger.info(f"[ok] secret fetched: {secret_id}")
        return value

    def batch_get_secret_value(self, secret_ids: list[str]) -> list[dict[str, Any]]:
        """Get multiple secret values in a single call."""

        response = self._client.batch_get_secret_value(SecretIdList=secret_ids)
        values: list[dict[str, Any]] = response.get("SecretValues", [])
        logger.info(f"[ok] secrets batch fetched ({len(values)}/{len(secret_ids)})")
        return values

    def describe_secret(self, secret_id: str) -> dict[str, Any]:
        """Describe metadata of a secret."""

        response: dict[str, Any] = self._client.describe_secret(SecretId=secret_id)
        logger.info(f"[ok] secret described: {secret_id}")
        return response

    def list_secrets(self) -> list[dict[str, Any]]:
        """List all secrets."""

        response = self._client.list_secrets()
        secrets: list[dict[str, Any]] = response.get("SecretList", [])
        logger.info(f"[ok] secrets listed ({len(secrets)} found)")
        return secrets

    def list_secret_version_ids(self, secret_id: str) -> list[dict[str, Any]]:
        """List all version ids of a secret."""

        response = self._client.list_secret_version_ids(SecretId=secret_id)
        versions: list[dict[str, Any]] = response.get("Versions", [])
        logger.info(f"[ok] secret versions listed: {secret_id} ({len(versions)} found)")
        return versions

    def update_secret_version_stage(
        self,
        secret_id: str,
        version_stage: str,
        move_to_version_id: str,
        remove_from_version_id: str = "",
    ) -> None:
        """Move a staging label from one secret version to another."""

        kwargs: dict[str, Any] = {
            "SecretId": secret_id,
            "VersionStage": version_stage,
            "MoveToVersionId": move_to_version_id,
        }
        if remove_from_version_id:
            kwargs["RemoveFromVersionId"] = remove_from_version_id
        self._client.update_secret_version_stage(**kwargs)
        logger.info(f"[ok] secret version stage updated: {secret_id} {version_stage}")

    def delete_secret(self, secret_id: str, force_delete: bool = False) -> None:
        """Delete a secret. Pass force_delete=True to skip the recovery window."""

        kwargs: dict[str, Any] = {"SecretId": secret_id}
        if force_delete:
            kwargs["ForceDeleteWithoutRecovery"] = True
        self._client.delete_secret(**kwargs)
        logger.info(f"[ok] secret deleted: {secret_id} (force={force_delete})")

    def restore_secret(self, secret_id: str) -> None:
        """Cancel a scheduled secret deletion."""

        self._client.restore_secret(SecretId=secret_id)
        logger.info(f"[ok] secret restored: {secret_id}")

    def rotate_secret(self, secret_id: str, rotation_lambda_arn: str = "") -> None:
        """Trigger rotation of a secret using the configured Lambda."""

        kwargs: dict[str, Any] = {"SecretId": secret_id}
        if rotation_lambda_arn:
            kwargs["RotationLambdaARN"] = rotation_lambda_arn
        self._client.rotate_secret(**kwargs)
        logger.info(f"[ok] secret rotation triggered: {secret_id}")

    def get_random_password(
        self, length: int = 32, exclude_punctuation: bool = False
    ) -> str:
        """Generate a random password from the Secrets Manager service."""

        response = self._client.get_random_password(
            PasswordLength=length, ExcludePunctuation=exclude_punctuation
        )
        password: str = response["RandomPassword"]
        logger.info(f"[ok] random password generated (length={length})")
        return password

    def replicate_secret_to_regions(
        self, secret_id: str, regions: list[str]
    ) -> list[dict[str, Any]]:
        """Replicate a secret to additional regions."""

        response = self._client.replicate_secret_to_regions(
            SecretId=secret_id,
            AddReplicaRegions=[{"Region": r} for r in regions],
        )
        statuses: list[dict[str, Any]] = response.get("ReplicationStatus", [])
        logger.info(f"[ok] secret replicated: {secret_id} -> {regions}")
        return statuses

    def put_resource_policy(self, secret_id: str, policy: dict[str, Any]) -> None:
        """Attach a resource-based policy to a secret."""

        self._client.put_resource_policy(
            SecretId=secret_id, ResourcePolicy=json.dumps(policy)
        )
        logger.info(f"[ok] resource policy set: {secret_id}")

    def get_resource_policy(self, secret_id: str) -> dict[str, Any]:
        """Get the resource-based policy attached to a secret."""

        response = self._client.get_resource_policy(SecretId=secret_id)
        policy: dict[str, Any] = json.loads(response.get("ResourcePolicy", "{}"))
        logger.info(f"[ok] resource policy fetched: {secret_id}")
        return policy

    def delete_resource_policy(self, secret_id: str) -> None:
        """Remove the resource-based policy from a secret."""

        self._client.delete_resource_policy(SecretId=secret_id)
        logger.info(f"[ok] resource policy deleted: {secret_id}")

    def validate_resource_policy(
        self, policy: dict[str, Any], secret_id: str = ""
    ) -> dict[str, Any]:
        """Validate a resource policy against Secrets Manager rules."""

        kwargs: dict[str, Any] = {"ResourcePolicy": json.dumps(policy)}
        if secret_id:
            kwargs["SecretId"] = secret_id
        response: dict[str, Any] = self._client.validate_resource_policy(**kwargs)
        logger.info(f"[ok] resource policy validated: valid={response.get('PolicyValidationPassed')}")
        return response

    def tag_resource(self, secret_id: str, tags: dict[str, str]) -> None:
        """Attach tags to a secret."""

        self._client.tag_resource(
            SecretId=secret_id,
            Tags=[{"Key": k, "Value": v} for k, v in tags.items()],
        )
        logger.info(f"[ok] secret tagged: {secret_id} ({len(tags)} tags)")

    def untag_resource(self, secret_id: str, tag_keys: list[str]) -> None:
        """Remove tags from a secret."""

        self._client.untag_resource(SecretId=secret_id, TagKeys=tag_keys)
        logger.info(f"[ok] secret untagged: {secret_id} ({len(tag_keys)} keys)")
