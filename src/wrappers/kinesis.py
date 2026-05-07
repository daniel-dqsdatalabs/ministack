import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KinesisWrapper:
    """Wrapper for the basic operations of Kinesis on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("kinesis")

    def create_stream(self, stream_name: str, shard_count: int) -> None:
        """Create a Kinesis stream with a fixed shard count."""

        self._client.create_stream(StreamName=stream_name, ShardCount=shard_count)
        logger.info(f"[ok] stream created: {stream_name} (shards={shard_count})")

    def delete_stream(self, stream_name: str) -> None:
        """Delete a stream by name."""

        self._client.delete_stream(StreamName=stream_name)
        logger.info(f"[ok] stream deleted: {stream_name}")

    def describe_stream(self, stream_name: str) -> dict[str, Any]:
        """Describe a stream by name."""

        response = self._client.describe_stream(StreamName=stream_name)
        description: dict[str, Any] = response.get("StreamDescription", {})
        logger.info(f"[ok] stream described: {stream_name}")
        return description

    def describe_stream_summary(self, stream_name: str) -> dict[str, Any]:
        """Describe summary metadata for a stream."""

        response = self._client.describe_stream_summary(StreamName=stream_name)
        summary: dict[str, Any] = response.get("StreamDescriptionSummary", {})
        logger.info(f"[ok] stream summary fetched: {stream_name}")
        return summary

    def list_streams(self) -> list[str]:
        """List all stream names."""

        response = self._client.list_streams()
        names: list[str] = response.get("StreamNames", [])
        logger.info(f"[ok] streams listed ({len(names)} found)")
        return names

    def list_shards(self, stream_name: str) -> list[dict[str, Any]]:
        """List shards for a stream."""

        response = self._client.list_shards(StreamName=stream_name)
        shards: list[dict[str, Any]] = response.get("Shards", [])
        logger.info(f"[ok] shards listed: {stream_name} ({len(shards)} found)")
        return shards

    def merge_shards(
        self, stream_name: str, shard_to_merge: str, adjacent_shard_to_merge: str
    ) -> None:
        """Merge two adjacent shards into one."""

        self._client.merge_shards(
            StreamName=stream_name,
            ShardToMerge=shard_to_merge,
            AdjacentShardToMerge=adjacent_shard_to_merge,
        )
        logger.info(f"[ok] shards merged: {stream_name} {shard_to_merge}+{adjacent_shard_to_merge}")

    def split_shard(
        self, stream_name: str, shard_to_split: str, new_starting_hash_key: str
    ) -> None:
        """Split a shard at the given hash key."""

        self._client.split_shard(
            StreamName=stream_name,
            ShardToSplit=shard_to_split,
            NewStartingHashKey=new_starting_hash_key,
        )
        logger.info(f"[ok] shard split: {stream_name} {shard_to_split}")

    def update_shard_count(
        self, stream_name: str, target_shard_count: int, scaling_type: str = "UNIFORM_SCALING"
    ) -> None:
        """Update the shard count of a stream."""

        self._client.update_shard_count(
            StreamName=stream_name,
            TargetShardCount=target_shard_count,
            ScalingType=scaling_type,
        )
        logger.info(f"[ok] shard count updated: {stream_name} -> {target_shard_count}")

    def get_shard_iterator(
        self,
        stream_name: str,
        shard_id: str,
        shard_iterator_type: str,
        starting_sequence_number: str = "",
    ) -> str:
        """Get a shard iterator to start reading from a shard."""

        kwargs: dict[str, Any] = {
            "StreamName": stream_name,
            "ShardId": shard_id,
            "ShardIteratorType": shard_iterator_type,
        }
        if starting_sequence_number:
            kwargs["StartingSequenceNumber"] = starting_sequence_number
        response = self._client.get_shard_iterator(**kwargs)
        iterator: str = response["ShardIterator"]
        logger.info(f"[ok] shard iterator obtained: {stream_name}/{shard_id}")
        return iterator

    def get_records(self, shard_iterator: str, limit: int = 1000) -> dict[str, Any]:
        """Read records from a shard iterator."""

        response: dict[str, Any] = self._client.get_records(
            ShardIterator=shard_iterator, Limit=limit
        )
        records = response.get("Records", [])
        logger.info(f"[ok] records read ({len(records)} fetched)")
        return response

    def put_record(self, stream_name: str, data: bytes, partition_key: str) -> str:
        """Put a single record into a stream."""

        response = self._client.put_record(
            StreamName=stream_name,
            Data=data,
            PartitionKey=partition_key,
        )
        sequence_number: str = response["SequenceNumber"]
        logger.info(f"[ok] record put: {stream_name} seq={sequence_number}")
        return sequence_number

    def put_records(
        self, stream_name: str, records: list[tuple[bytes, str]]
    ) -> list[dict[str, Any]]:
        """Put multiple records (data, partition_key) into a stream."""

        response = self._client.put_records(
            StreamName=stream_name,
            Records=[{"Data": data, "PartitionKey": key} for data, key in records],
        )
        results: list[dict[str, Any]] = response.get("Records", [])
        failed = response.get("FailedRecordCount", 0)
        logger.info(f"[ok] records put: {stream_name} ({len(results)} sent, {failed} failed)")
        return results

    def increase_stream_retention_period(
        self, stream_name: str, retention_period_hours: int
    ) -> None:
        """Increase the data retention period of a stream."""

        self._client.increase_stream_retention_period(
            StreamName=stream_name, RetentionPeriodHours=retention_period_hours
        )
        logger.info(f"[ok] retention increased: {stream_name} -> {retention_period_hours}h")

    def decrease_stream_retention_period(
        self, stream_name: str, retention_period_hours: int
    ) -> None:
        """Decrease the data retention period of a stream."""

        self._client.decrease_stream_retention_period(
            StreamName=stream_name, RetentionPeriodHours=retention_period_hours
        )
        logger.info(f"[ok] retention decreased: {stream_name} -> {retention_period_hours}h")

    def enable_enhanced_monitoring(
        self, stream_name: str, shard_level_metrics: list[str]
    ) -> None:
        """Enable enhanced shard-level monitoring on a stream."""

        self._client.enable_enhanced_monitoring(
            StreamName=stream_name, ShardLevelMetrics=shard_level_metrics
        )
        logger.info(f"[ok] enhanced monitoring enabled: {stream_name}")

    def disable_enhanced_monitoring(
        self, stream_name: str, shard_level_metrics: list[str]
    ) -> None:
        """Disable enhanced shard-level monitoring on a stream."""

        self._client.disable_enhanced_monitoring(
            StreamName=stream_name, ShardLevelMetrics=shard_level_metrics
        )
        logger.info(f"[ok] enhanced monitoring disabled: {stream_name}")

    def start_stream_encryption(self, stream_name: str, key_id: str) -> None:
        """Start KMS encryption for a stream."""

        self._client.start_stream_encryption(
            StreamName=stream_name, EncryptionType="KMS", KeyId=key_id
        )
        logger.info(f"[ok] encryption started: {stream_name}")

    def stop_stream_encryption(self, stream_name: str, key_id: str) -> None:
        """Stop KMS encryption for a stream."""

        self._client.stop_stream_encryption(
            StreamName=stream_name, EncryptionType="KMS", KeyId=key_id
        )
        logger.info(f"[ok] encryption stopped: {stream_name}")

    def register_stream_consumer(self, stream_arn: str, consumer_name: str) -> str:
        """Register an enhanced fan-out consumer for a stream."""

        response = self._client.register_stream_consumer(
            StreamARN=stream_arn, ConsumerName=consumer_name
        )
        arn: str = response["Consumer"]["ConsumerARN"]
        logger.info(f"[ok] consumer registered: {consumer_name} -> {arn}")
        return arn

    def deregister_stream_consumer(self, stream_arn: str, consumer_name: str) -> None:
        """Deregister an enhanced fan-out consumer."""

        self._client.deregister_stream_consumer(
            StreamARN=stream_arn, ConsumerName=consumer_name
        )
        logger.info(f"[ok] consumer deregistered: {consumer_name}")

    def describe_stream_consumer(self, stream_arn: str, consumer_name: str) -> dict[str, Any]:
        """Describe a registered consumer."""

        response = self._client.describe_stream_consumer(
            StreamARN=stream_arn, ConsumerName=consumer_name
        )
        consumer: dict[str, Any] = response.get("ConsumerDescription", {})
        logger.info(f"[ok] consumer described: {consumer_name}")
        return consumer

    def list_stream_consumers(self, stream_arn: str) -> list[dict[str, Any]]:
        """List consumers registered for a stream."""

        response = self._client.list_stream_consumers(StreamARN=stream_arn)
        consumers: list[dict[str, Any]] = response.get("Consumers", [])
        logger.info(f"[ok] consumers listed: {stream_arn} ({len(consumers)} found)")
        return consumers

    def add_tags_to_stream(self, stream_name: str, tags: dict[str, str]) -> None:
        """Attach tags to a stream."""

        self._client.add_tags_to_stream(StreamName=stream_name, Tags=tags)
        logger.info(f"[ok] tags added: {stream_name} ({len(tags)} tags)")

    def remove_tags_from_stream(self, stream_name: str, tag_keys: list[str]) -> None:
        """Remove tags from a stream."""

        self._client.remove_tags_from_stream(StreamName=stream_name, TagKeys=tag_keys)
        logger.info(f"[ok] tags removed: {stream_name} ({len(tag_keys)} keys)")

    def list_tags_for_stream(self, stream_name: str) -> list[dict[str, str]]:
        """List tags attached to a stream."""

        response = self._client.list_tags_for_stream(StreamName=stream_name)
        tags: list[dict[str, str]] = response.get("Tags", [])
        logger.info(f"[ok] tags listed: {stream_name} ({len(tags)} found)")
        return tags
