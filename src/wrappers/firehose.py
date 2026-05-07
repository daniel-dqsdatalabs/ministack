import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FirehoseWrapper:
    """Wrapper for the basic operations of Kinesis Data Firehose on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("firehose")

    def create_delivery_stream(
        self,
        stream_name: str,
        configuration: dict[str, Any],
        stream_type: str = "DirectPut",
    ) -> str:
        """Create a Firehose delivery stream and return its ARN."""

        kwargs: dict[str, Any] = {
            "DeliveryStreamName": stream_name,
            "DeliveryStreamType": stream_type,
            **configuration,
        }
        response = self._client.create_delivery_stream(**kwargs)
        arn: str = response["DeliveryStreamARN"]
        logger.info(f"[ok] delivery stream created: {stream_name} -> {arn}")
        return arn

    def delete_delivery_stream(self, stream_name: str) -> None:
        """Delete a delivery stream by name."""

        self._client.delete_delivery_stream(DeliveryStreamName=stream_name)
        logger.info(f"[ok] delivery stream deleted: {stream_name}")

    def describe_delivery_stream(self, stream_name: str) -> dict[str, Any]:
        """Describe a delivery stream by name."""

        response = self._client.describe_delivery_stream(DeliveryStreamName=stream_name)
        description: dict[str, Any] = response.get("DeliveryStreamDescription", {})
        logger.info(f"[ok] delivery stream described: {stream_name}")
        return description

    def list_delivery_streams(self) -> list[str]:
        """List all delivery stream names."""

        response = self._client.list_delivery_streams()
        names: list[str] = response.get("DeliveryStreamNames", [])
        logger.info(f"[ok] delivery streams listed ({len(names)} found)")
        return names

    def put_record(self, stream_name: str, data: bytes) -> str:
        """Put a single record into a delivery stream."""

        response = self._client.put_record(
            DeliveryStreamName=stream_name, Record={"Data": data}
        )
        record_id: str = response["RecordId"]
        logger.info(f"[ok] record put: {stream_name} id={record_id}")
        return record_id

    def put_record_batch(
        self, stream_name: str, records: list[bytes]
    ) -> list[dict[str, Any]]:
        """Put multiple records into a delivery stream in a single call."""

        response = self._client.put_record_batch(
            DeliveryStreamName=stream_name,
            Records=[{"Data": r} for r in records],
        )
        results: list[dict[str, Any]] = response.get("RequestResponses", [])
        failed = response.get("FailedPutCount", 0)
        logger.info(f"[ok] records batch put: {stream_name} ({len(results)} sent, {failed} failed)")
        return results

    def update_destination(
        self,
        stream_name: str,
        version_id: str,
        destination_id: str,
        configuration: dict[str, Any],
    ) -> None:
        """Update the destination configuration of a delivery stream."""

        kwargs: dict[str, Any] = {
            "DeliveryStreamName": stream_name,
            "CurrentDeliveryStreamVersionId": version_id,
            "DestinationId": destination_id,
            **configuration,
        }
        self._client.update_destination(**kwargs)
        logger.info(f"[ok] destination updated: {stream_name} dest={destination_id}")

    def start_delivery_stream_encryption(
        self, stream_name: str, key_arn: str = "", key_type: str = "AWS_OWNED_CMK"
    ) -> None:
        """Enable server-side encryption on a delivery stream."""

        config: dict[str, Any] = {"KeyType": key_type}
        if key_arn:
            config["KeyARN"] = key_arn
        self._client.start_delivery_stream_encryption(
            DeliveryStreamName=stream_name,
            DeliveryStreamEncryptionConfigurationInput=config,
        )
        logger.info(f"[ok] encryption started: {stream_name}")

    def stop_delivery_stream_encryption(self, stream_name: str) -> None:
        """Disable server-side encryption on a delivery stream."""

        self._client.stop_delivery_stream_encryption(DeliveryStreamName=stream_name)
        logger.info(f"[ok] encryption stopped: {stream_name}")

    def tag_delivery_stream(self, stream_name: str, tags: dict[str, str]) -> None:
        """Attach tags to a delivery stream."""

        self._client.tag_delivery_stream(
            DeliveryStreamName=stream_name,
            Tags=[{"Key": k, "Value": v} for k, v in tags.items()],
        )
        logger.info(f"[ok] delivery stream tagged: {stream_name} ({len(tags)} tags)")

    def untag_delivery_stream(self, stream_name: str, tag_keys: list[str]) -> None:
        """Remove tags from a delivery stream."""

        self._client.untag_delivery_stream(DeliveryStreamName=stream_name, TagKeys=tag_keys)
        logger.info(f"[ok] delivery stream untagged: {stream_name} ({len(tag_keys)} keys)")

    def list_tags_for_delivery_stream(self, stream_name: str) -> list[dict[str, str]]:
        """List tags attached to a delivery stream."""

        response = self._client.list_tags_for_delivery_stream(DeliveryStreamName=stream_name)
        tags: list[dict[str, str]] = response.get("Tags", [])
        logger.info(f"[ok] delivery stream tags listed: {stream_name} ({len(tags)} found)")
        return tags
