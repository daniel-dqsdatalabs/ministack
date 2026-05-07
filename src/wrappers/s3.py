import json
import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class S3Wrapper:
    """Wrapper for the basic operations of S3 on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("s3")

    # --- Buckets ---

    def create_bucket(self, bucket: str) -> None:
        """Create a bucket."""

        self._client.create_bucket(Bucket=bucket)
        logger.info(f"[ok] bucket created: {bucket}")

    def delete_bucket(self, bucket: str) -> None:
        """Delete an empty bucket."""

        self._client.delete_bucket(Bucket=bucket)
        logger.info(f"[ok] bucket deleted: {bucket}")

    def list_buckets(self) -> list[dict[str, Any]]:
        """List all buckets."""

        response = self._client.list_buckets()
        buckets: list[dict[str, Any]] = response.get("Buckets", [])
        logger.info(f"[ok] buckets listed ({len(buckets)} found)")
        return buckets

    def head_bucket(self, bucket: str) -> dict[str, Any]:
        """Check if a bucket exists and is accessible."""

        response: dict[str, Any] = self._client.head_bucket(Bucket=bucket)
        logger.info(f"[ok] bucket head: {bucket}")
        return response

    def get_bucket_location(self, bucket: str) -> str:
        """Get the region a bucket lives in."""

        response = self._client.get_bucket_location(Bucket=bucket)
        location: str = response.get("LocationConstraint") or "us-east-1"
        logger.info(f"[ok] bucket location: {bucket} -> {location}")
        return location

    # --- Objects ---

    def put_object(
        self,
        bucket: str,
        key: str,
        body: bytes | str,
        content_type: str = "",
    ) -> None:
        """Upload an object to a bucket."""

        kwargs: dict[str, Any] = {"Bucket": bucket, "Key": key, "Body": body}
        if content_type:
            kwargs["ContentType"] = content_type
        self._client.put_object(**kwargs)
        logger.info(f"[ok] object put: {bucket}/{key}")

    def get_object(self, bucket: str, key: str) -> bytes:
        """Download an object's body as bytes."""

        response = self._client.get_object(Bucket=bucket, Key=key)
        body: bytes = response["Body"].read()
        logger.info(f"[ok] object fetched: {bucket}/{key} ({len(body)} bytes)")
        return body

    def head_object(self, bucket: str, key: str) -> dict[str, Any]:
        """Get metadata of an object without downloading it."""

        response: dict[str, Any] = self._client.head_object(Bucket=bucket, Key=key)
        logger.info(f"[ok] object head: {bucket}/{key}")
        return response

    def delete_object(self, bucket: str, key: str) -> None:
        """Delete a single object."""

        self._client.delete_object(Bucket=bucket, Key=key)
        logger.info(f"[ok] object deleted: {bucket}/{key}")

    def delete_objects(self, bucket: str, keys: list[str]) -> list[dict[str, Any]]:
        """Delete multiple objects in a single call."""

        response = self._client.delete_objects(
            Bucket=bucket,
            Delete={"Objects": [{"Key": k} for k in keys]},
        )
        deleted: list[dict[str, Any]] = response.get("Deleted", [])
        logger.info(f"[ok] objects deleted: {bucket} ({len(deleted)}/{len(keys)})")
        return deleted

    def copy_object(
        self, bucket: str, key: str, source_bucket: str, source_key: str
    ) -> None:
        """Copy an object from one location to another."""

        self._client.copy_object(
            Bucket=bucket,
            Key=key,
            CopySource={"Bucket": source_bucket, "Key": source_key},
        )
        logger.info(f"[ok] object copied: {source_bucket}/{source_key} -> {bucket}/{key}")

    def list_objects(self, bucket: str, prefix: str = "") -> list[dict[str, Any]]:
        """List objects in a bucket (v1 API)."""

        response = self._client.list_objects(Bucket=bucket, Prefix=prefix)
        objects: list[dict[str, Any]] = response.get("Contents", [])
        logger.info(f"[ok] objects listed: {bucket} prefix={prefix!r} ({len(objects)} found)")
        return objects

    def list_objects_v2(self, bucket: str, prefix: str = "") -> list[dict[str, Any]]:
        """List objects in a bucket (v2 API)."""

        response = self._client.list_objects_v2(Bucket=bucket, Prefix=prefix)
        objects: list[dict[str, Any]] = response.get("Contents", [])
        logger.info(f"[ok] objects listed v2: {bucket} prefix={prefix!r} ({len(objects)} found)")
        return objects

    def list_object_versions(self, bucket: str, prefix: str = "") -> dict[str, Any]:
        """List object versions in a versioned bucket."""

        response: dict[str, Any] = self._client.list_object_versions(
            Bucket=bucket, Prefix=prefix
        )
        versions = response.get("Versions", [])
        logger.info(f"[ok] object versions listed: {bucket} ({len(versions)} versions)")
        return response

    # --- Object tagging / retention / legal hold ---

    def put_object_tagging(self, bucket: str, key: str, tags: dict[str, str]) -> None:
        """Set tags on an object."""

        self._client.put_object_tagging(
            Bucket=bucket,
            Key=key,
            Tagging={"TagSet": [{"Key": k, "Value": v} for k, v in tags.items()]},
        )
        logger.info(f"[ok] object tagged: {bucket}/{key} ({len(tags)} tags)")

    def get_object_tagging(self, bucket: str, key: str) -> list[dict[str, str]]:
        """Get tags attached to an object."""

        response = self._client.get_object_tagging(Bucket=bucket, Key=key)
        tags: list[dict[str, str]] = response.get("TagSet", [])
        logger.info(f"[ok] object tags fetched: {bucket}/{key} ({len(tags)} found)")
        return tags

    def delete_object_tagging(self, bucket: str, key: str) -> None:
        """Remove all tags from an object."""

        self._client.delete_object_tagging(Bucket=bucket, Key=key)
        logger.info(f"[ok] object tags deleted: {bucket}/{key}")

    def put_object_retention(
        self, bucket: str, key: str, mode: str, retain_until: str
    ) -> None:
        """Set retention configuration on an object."""

        self._client.put_object_retention(
            Bucket=bucket,
            Key=key,
            Retention={"Mode": mode, "RetainUntilDate": retain_until},
        )
        logger.info(f"[ok] object retention set: {bucket}/{key} mode={mode}")

    def get_object_retention(self, bucket: str, key: str) -> dict[str, Any]:
        """Get retention configuration of an object."""

        response = self._client.get_object_retention(Bucket=bucket, Key=key)
        retention: dict[str, Any] = response.get("Retention", {})
        logger.info(f"[ok] object retention fetched: {bucket}/{key}")
        return retention

    def put_object_legal_hold(self, bucket: str, key: str, on: bool) -> None:
        """Enable or disable legal hold on an object."""

        self._client.put_object_legal_hold(
            Bucket=bucket,
            Key=key,
            LegalHold={"Status": "ON" if on else "OFF"},
        )
        logger.info(f"[ok] object legal hold: {bucket}/{key} -> {'ON' if on else 'OFF'}")

    def get_object_legal_hold(self, bucket: str, key: str) -> str:
        """Get legal hold status of an object."""

        response = self._client.get_object_legal_hold(Bucket=bucket, Key=key)
        status: str = response.get("LegalHold", {}).get("Status", "OFF")
        logger.info(f"[ok] object legal hold fetched: {bucket}/{key} -> {status}")
        return status

    # --- Multipart uploads ---

    def create_multipart_upload(self, bucket: str, key: str) -> str:
        """Initiate a multipart upload and return the upload id."""

        response = self._client.create_multipart_upload(Bucket=bucket, Key=key)
        upload_id: str = response["UploadId"]
        logger.info(f"[ok] multipart upload created: {bucket}/{key} -> {upload_id}")
        return upload_id

    def upload_part(
        self, bucket: str, key: str, upload_id: str, part_number: int, body: bytes
    ) -> str:
        """Upload a single part of a multipart upload and return its ETag."""

        response = self._client.upload_part(
            Bucket=bucket,
            Key=key,
            UploadId=upload_id,
            PartNumber=part_number,
            Body=body,
        )
        etag: str = response["ETag"]
        logger.info(f"[ok] part uploaded: {bucket}/{key} part={part_number}")
        return etag

    def upload_part_copy(
        self,
        bucket: str,
        key: str,
        upload_id: str,
        part_number: int,
        source_bucket: str,
        source_key: str,
    ) -> str:
        """Upload a part by copying from an existing object and return its ETag."""

        response = self._client.upload_part_copy(
            Bucket=bucket,
            Key=key,
            UploadId=upload_id,
            PartNumber=part_number,
            CopySource={"Bucket": source_bucket, "Key": source_key},
        )
        etag: str = response["CopyPartResult"]["ETag"]
        logger.info(f"[ok] part copied: {source_bucket}/{source_key} -> {bucket}/{key} part={part_number}")
        return etag

    def complete_multipart_upload(
        self,
        bucket: str,
        key: str,
        upload_id: str,
        parts: list[tuple[int, str]],
    ) -> str:
        """Finalize a multipart upload from (part_number, etag) pairs and return the object ETag."""

        response = self._client.complete_multipart_upload(
            Bucket=bucket,
            Key=key,
            UploadId=upload_id,
            MultipartUpload={
                "Parts": [{"PartNumber": n, "ETag": etag} for n, etag in parts]
            },
        )
        etag: str = response.get("ETag", "")
        logger.info(f"[ok] multipart upload completed: {bucket}/{key} ({len(parts)} parts)")
        return etag

    def abort_multipart_upload(self, bucket: str, key: str, upload_id: str) -> None:
        """Abort a multipart upload and discard its parts."""

        self._client.abort_multipart_upload(Bucket=bucket, Key=key, UploadId=upload_id)
        logger.info(f"[ok] multipart upload aborted: {bucket}/{key} id={upload_id}")

    def list_multipart_uploads(self, bucket: str) -> list[dict[str, Any]]:
        """List in-progress multipart uploads in a bucket."""

        response = self._client.list_multipart_uploads(Bucket=bucket)
        uploads: list[dict[str, Any]] = response.get("Uploads", [])
        logger.info(f"[ok] multipart uploads listed: {bucket} ({len(uploads)} found)")
        return uploads

    def list_parts(self, bucket: str, key: str, upload_id: str) -> list[dict[str, Any]]:
        """List parts uploaded for a multipart upload."""

        response = self._client.list_parts(Bucket=bucket, Key=key, UploadId=upload_id)
        parts: list[dict[str, Any]] = response.get("Parts", [])
        logger.info(f"[ok] parts listed: {bucket}/{key} ({len(parts)} parts)")
        return parts

    # --- Bucket policy ---

    def put_bucket_policy(self, bucket: str, policy: dict[str, Any]) -> None:
        """Set the bucket policy."""

        self._client.put_bucket_policy(Bucket=bucket, Policy=json.dumps(policy))
        logger.info(f"[ok] bucket policy set: {bucket}")

    def get_bucket_policy(self, bucket: str) -> dict[str, Any]:
        """Get the bucket policy as a parsed dict."""

        response = self._client.get_bucket_policy(Bucket=bucket)
        policy: dict[str, Any] = json.loads(response.get("Policy", "{}"))
        logger.info(f"[ok] bucket policy fetched: {bucket}")
        return policy

    def delete_bucket_policy(self, bucket: str) -> None:
        """Delete the bucket policy."""

        self._client.delete_bucket_policy(Bucket=bucket)
        logger.info(f"[ok] bucket policy deleted: {bucket}")

    # --- Versioning ---

    def put_bucket_versioning(self, bucket: str, enabled: bool) -> None:
        """Enable or suspend versioning on a bucket."""

        self._client.put_bucket_versioning(
            Bucket=bucket,
            VersioningConfiguration={"Status": "Enabled" if enabled else "Suspended"},
        )
        logger.info(f"[ok] bucket versioning: {bucket} -> {'Enabled' if enabled else 'Suspended'}")

    def get_bucket_versioning(self, bucket: str) -> str:
        """Get the versioning status of a bucket."""

        response = self._client.get_bucket_versioning(Bucket=bucket)
        status: str = response.get("Status", "Disabled")
        logger.info(f"[ok] bucket versioning fetched: {bucket} -> {status}")
        return status

    # --- Encryption ---

    def put_bucket_encryption(
        self, bucket: str, sse_algorithm: str = "AES256", kms_key_id: str = ""
    ) -> None:
        """Set default server-side encryption for a bucket."""

        default: dict[str, Any] = {"SSEAlgorithm": sse_algorithm}
        if kms_key_id:
            default["KMSMasterKeyID"] = kms_key_id
        self._client.put_bucket_encryption(
            Bucket=bucket,
            ServerSideEncryptionConfiguration={
                "Rules": [{"ApplyServerSideEncryptionByDefault": default}]
            },
        )
        logger.info(f"[ok] bucket encryption set: {bucket} sse={sse_algorithm}")

    def get_bucket_encryption(self, bucket: str) -> dict[str, Any]:
        """Get the default encryption configuration of a bucket."""

        response = self._client.get_bucket_encryption(Bucket=bucket)
        config: dict[str, Any] = response.get("ServerSideEncryptionConfiguration", {})
        logger.info(f"[ok] bucket encryption fetched: {bucket}")
        return config

    def delete_bucket_encryption(self, bucket: str) -> None:
        """Delete the default encryption configuration of a bucket."""

        self._client.delete_bucket_encryption(Bucket=bucket)
        logger.info(f"[ok] bucket encryption deleted: {bucket}")

    # --- Lifecycle ---

    def put_bucket_lifecycle(self, bucket: str, rules: list[dict[str, Any]]) -> None:
        """Set lifecycle rules on a bucket."""

        self._client.put_bucket_lifecycle(
            Bucket=bucket, LifecycleConfiguration={"Rules": rules}
        )
        logger.info(f"[ok] bucket lifecycle set: {bucket} ({len(rules)} rules)")

    def get_bucket_lifecycle(self, bucket: str) -> list[dict[str, Any]]:
        """Get lifecycle rules of a bucket."""

        response = self._client.get_bucket_lifecycle(Bucket=bucket)
        rules: list[dict[str, Any]] = response.get("Rules", [])
        logger.info(f"[ok] bucket lifecycle fetched: {bucket} ({len(rules)} rules)")
        return rules

    def delete_bucket_lifecycle(self, bucket: str) -> None:
        """Delete lifecycle rules of a bucket."""

        self._client.delete_bucket_lifecycle(Bucket=bucket)
        logger.info(f"[ok] bucket lifecycle deleted: {bucket}")

    # --- CORS ---

    def put_bucket_cors(self, bucket: str, rules: list[dict[str, Any]]) -> None:
        """Set CORS rules on a bucket."""

        self._client.put_bucket_cors(
            Bucket=bucket, CORSConfiguration={"CORSRules": rules}
        )
        logger.info(f"[ok] bucket cors set: {bucket} ({len(rules)} rules)")

    def get_bucket_cors(self, bucket: str) -> list[dict[str, Any]]:
        """Get CORS rules of a bucket."""

        response = self._client.get_bucket_cors(Bucket=bucket)
        rules: list[dict[str, Any]] = response.get("CORSRules", [])
        logger.info(f"[ok] bucket cors fetched: {bucket} ({len(rules)} rules)")
        return rules

    def delete_bucket_cors(self, bucket: str) -> None:
        """Delete CORS rules from a bucket."""

        self._client.delete_bucket_cors(Bucket=bucket)
        logger.info(f"[ok] bucket cors deleted: {bucket}")

    # --- ACL ---

    def put_bucket_acl(self, bucket: str, acl: str) -> None:
        """Set a canned ACL on a bucket (e.g. 'private', 'public-read')."""

        self._client.put_bucket_acl(Bucket=bucket, ACL=acl)
        logger.info(f"[ok] bucket acl set: {bucket} -> {acl}")

    def get_bucket_acl(self, bucket: str) -> dict[str, Any]:
        """Get the ACL of a bucket."""

        response: dict[str, Any] = self._client.get_bucket_acl(Bucket=bucket)
        logger.info(f"[ok] bucket acl fetched: {bucket}")
        return response

    # --- Tagging ---

    def put_bucket_tagging(self, bucket: str, tags: dict[str, str]) -> None:
        """Set tags on a bucket."""

        self._client.put_bucket_tagging(
            Bucket=bucket,
            Tagging={"TagSet": [{"Key": k, "Value": v} for k, v in tags.items()]},
        )
        logger.info(f"[ok] bucket tagged: {bucket} ({len(tags)} tags)")

    def get_bucket_tagging(self, bucket: str) -> list[dict[str, str]]:
        """Get tags attached to a bucket."""

        response = self._client.get_bucket_tagging(Bucket=bucket)
        tags: list[dict[str, str]] = response.get("TagSet", [])
        logger.info(f"[ok] bucket tags fetched: {bucket} ({len(tags)} found)")
        return tags

    def delete_bucket_tagging(self, bucket: str) -> None:
        """Remove all tags from a bucket."""

        self._client.delete_bucket_tagging(Bucket=bucket)
        logger.info(f"[ok] bucket tags deleted: {bucket}")

    # --- Notification ---

    def put_bucket_notification(self, bucket: str, configuration: dict[str, Any]) -> None:
        """Set the notification configuration of a bucket."""

        self._client.put_bucket_notification_configuration(
            Bucket=bucket, NotificationConfiguration=configuration
        )
        logger.info(f"[ok] bucket notification set: {bucket}")

    def get_bucket_notification(self, bucket: str) -> dict[str, Any]:
        """Get the notification configuration of a bucket."""

        response: dict[str, Any] = self._client.get_bucket_notification_configuration(
            Bucket=bucket
        )
        logger.info(f"[ok] bucket notification fetched: {bucket}")
        return response

    # --- Logging ---

    def put_bucket_logging(self, bucket: str, configuration: dict[str, Any]) -> None:
        """Set the logging configuration of a bucket."""

        self._client.put_bucket_logging(
            Bucket=bucket, BucketLoggingStatus=configuration
        )
        logger.info(f"[ok] bucket logging set: {bucket}")

    def get_bucket_logging(self, bucket: str) -> dict[str, Any]:
        """Get the logging configuration of a bucket."""

        response = self._client.get_bucket_logging(Bucket=bucket)
        config: dict[str, Any] = response.get("LoggingEnabled", {})
        logger.info(f"[ok] bucket logging fetched: {bucket}")
        return config

    # --- Accelerate ---

    def put_bucket_accelerate(self, bucket: str, enabled: bool) -> None:
        """Enable or suspend transfer acceleration on a bucket."""

        self._client.put_bucket_accelerate_configuration(
            Bucket=bucket,
            AccelerateConfiguration={"Status": "Enabled" if enabled else "Suspended"},
        )
        logger.info(f"[ok] bucket accelerate: {bucket} -> {'Enabled' if enabled else 'Suspended'}")

    def get_bucket_accelerate(self, bucket: str) -> str:
        """Get the transfer acceleration status of a bucket."""

        response = self._client.get_bucket_accelerate_configuration(Bucket=bucket)
        status: str = response.get("Status", "Suspended")
        logger.info(f"[ok] bucket accelerate fetched: {bucket} -> {status}")
        return status

    # --- Request payment ---

    def put_bucket_request_payment(self, bucket: str, payer: str) -> None:
        """Set who pays for requests ('Requester' or 'BucketOwner')."""

        self._client.put_bucket_request_payment(
            Bucket=bucket, RequestPaymentConfiguration={"Payer": payer}
        )
        logger.info(f"[ok] bucket request payment: {bucket} -> {payer}")

    def get_bucket_request_payment(self, bucket: str) -> str:
        """Get the request payment configuration of a bucket."""

        response = self._client.get_bucket_request_payment(Bucket=bucket)
        payer: str = response.get("Payer", "BucketOwner")
        logger.info(f"[ok] bucket request payment fetched: {bucket} -> {payer}")
        return payer

    # --- Website ---

    def put_bucket_website(self, bucket: str, configuration: dict[str, Any]) -> None:
        """Configure a bucket as a static website."""

        self._client.put_bucket_website(Bucket=bucket, WebsiteConfiguration=configuration)
        logger.info(f"[ok] bucket website set: {bucket}")

    def get_bucket_website(self, bucket: str) -> dict[str, Any]:
        """Get the website configuration of a bucket."""

        response: dict[str, Any] = self._client.get_bucket_website(Bucket=bucket)
        logger.info(f"[ok] bucket website fetched: {bucket}")
        return response

    def delete_bucket_website(self, bucket: str) -> None:
        """Remove the website configuration from a bucket."""

        self._client.delete_bucket_website(Bucket=bucket)
        logger.info(f"[ok] bucket website deleted: {bucket}")

    # --- Object lock ---

    def put_object_lock_configuration(
        self, bucket: str, configuration: dict[str, Any]
    ) -> None:
        """Set the object lock configuration for a bucket."""

        self._client.put_object_lock_configuration(
            Bucket=bucket, ObjectLockConfiguration=configuration
        )
        logger.info(f"[ok] object lock configuration set: {bucket}")

    def get_object_lock_configuration(self, bucket: str) -> dict[str, Any]:
        """Get the object lock configuration of a bucket."""

        response = self._client.get_object_lock_configuration(Bucket=bucket)
        config: dict[str, Any] = response.get("ObjectLockConfiguration", {})
        logger.info(f"[ok] object lock configuration fetched: {bucket}")
        return config

    # --- Replication ---

    def put_bucket_replication(
        self, bucket: str, role_arn: str, rules: list[dict[str, Any]]
    ) -> None:
        """Set the replication configuration of a bucket."""

        self._client.put_bucket_replication(
            Bucket=bucket,
            ReplicationConfiguration={"Role": role_arn, "Rules": rules},
        )
        logger.info(f"[ok] bucket replication set: {bucket} ({len(rules)} rules)")

    def get_bucket_replication(self, bucket: str) -> dict[str, Any]:
        """Get the replication configuration of a bucket."""

        response = self._client.get_bucket_replication(Bucket=bucket)
        config: dict[str, Any] = response.get("ReplicationConfiguration", {})
        logger.info(f"[ok] bucket replication fetched: {bucket}")
        return config

    def delete_bucket_replication(self, bucket: str) -> None:
        """Delete the replication configuration of a bucket."""

        self._client.delete_bucket_replication(Bucket=bucket)
        logger.info(f"[ok] bucket replication deleted: {bucket}")

    # --- Ownership controls ---

    def put_bucket_ownership_controls(
        self, bucket: str, rules: list[dict[str, Any]]
    ) -> None:
        """Set the ownership controls of a bucket."""

        self._client.put_bucket_ownership_controls(
            Bucket=bucket, OwnershipControls={"Rules": rules}
        )
        logger.info(f"[ok] bucket ownership controls set: {bucket} ({len(rules)} rules)")

    def get_bucket_ownership_controls(self, bucket: str) -> list[dict[str, Any]]:
        """Get the ownership controls of a bucket."""

        response = self._client.get_bucket_ownership_controls(Bucket=bucket)
        rules: list[dict[str, Any]] = response.get("OwnershipControls", {}).get("Rules", [])
        logger.info(f"[ok] bucket ownership controls fetched: {bucket} ({len(rules)} rules)")
        return rules

    def delete_bucket_ownership_controls(self, bucket: str) -> None:
        """Delete the ownership controls of a bucket."""

        self._client.delete_bucket_ownership_controls(Bucket=bucket)
        logger.info(f"[ok] bucket ownership controls deleted: {bucket}")

    # --- Public access block ---

    def put_public_access_block(
        self, bucket: str, configuration: dict[str, bool]
    ) -> None:
        """Set the public access block configuration of a bucket."""

        self._client.put_public_access_block(
            Bucket=bucket, PublicAccessBlockConfiguration=configuration
        )
        logger.info(f"[ok] public access block set: {bucket}")

    def get_public_access_block(self, bucket: str) -> dict[str, bool]:
        """Get the public access block configuration of a bucket."""

        response = self._client.get_public_access_block(Bucket=bucket)
        config: dict[str, bool] = response.get("PublicAccessBlockConfiguration", {})
        logger.info(f"[ok] public access block fetched: {bucket}")
        return config

    def delete_public_access_block(self, bucket: str) -> None:
        """Delete the public access block configuration of a bucket."""

        self._client.delete_public_access_block(Bucket=bucket)
        logger.info(f"[ok] public access block deleted: {bucket}")
