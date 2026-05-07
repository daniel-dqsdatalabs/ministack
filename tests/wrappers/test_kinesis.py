import pytest

from wrappers.kinesis import KinesisWrapper


@pytest.fixture
def wrapper(boto3_client):
    return KinesisWrapper()


def test_create_stream(wrapper, boto3_client):
    wrapper.create_stream("s", 2)
    boto3_client.create_stream.assert_called_once_with(StreamName="s", ShardCount=2)


def test_delete_stream(wrapper, boto3_client):
    wrapper.delete_stream("s")
    boto3_client.delete_stream.assert_called_once_with(StreamName="s")


def test_describe_stream(wrapper, boto3_client):
    boto3_client.describe_stream.return_value = {"StreamDescription": {"StreamName": "s"}}
    assert wrapper.describe_stream("s") == {"StreamName": "s"}


def test_describe_stream_summary(wrapper, boto3_client):
    boto3_client.describe_stream_summary.return_value = {"StreamDescriptionSummary": {"x": 1}}
    assert wrapper.describe_stream_summary("s") == {"x": 1}


def test_list_streams(wrapper, boto3_client):
    boto3_client.list_streams.return_value = {"StreamNames": ["s1", "s2"]}
    assert wrapper.list_streams() == ["s1", "s2"]


def test_list_shards(wrapper, boto3_client):
    boto3_client.list_shards.return_value = {"Shards": [{"ShardId": "sh"}]}
    assert wrapper.list_shards("s") == [{"ShardId": "sh"}]


def test_merge_shards(wrapper, boto3_client):
    wrapper.merge_shards("s", "a", "b")
    boto3_client.merge_shards.assert_called_once_with(StreamName="s", ShardToMerge="a", AdjacentShardToMerge="b")


def test_split_shard(wrapper, boto3_client):
    wrapper.split_shard("s", "sh", "100")
    boto3_client.split_shard.assert_called_once_with(StreamName="s", ShardToSplit="sh", NewStartingHashKey="100")


def test_update_shard_count(wrapper, boto3_client):
    wrapper.update_shard_count("s", 4)
    boto3_client.update_shard_count.assert_called_once_with(
        StreamName="s", TargetShardCount=4, ScalingType="UNIFORM_SCALING"
    )


def test_get_shard_iterator(wrapper, boto3_client):
    boto3_client.get_shard_iterator.return_value = {"ShardIterator": "iter"}
    assert wrapper.get_shard_iterator("s", "sh", "TRIM_HORIZON") == "iter"


def test_get_records(wrapper, boto3_client):
    boto3_client.get_records.return_value = {"Records": [{"Data": b"x"}]}
    result = wrapper.get_records("iter", 100)
    assert result == {"Records": [{"Data": b"x"}]}


def test_put_record(wrapper, boto3_client):
    boto3_client.put_record.return_value = {"SequenceNumber": "123"}
    assert wrapper.put_record("s", b"data", "key") == "123"


def test_put_records(wrapper, boto3_client):
    boto3_client.put_records.return_value = {"Records": [{"SequenceNumber": "1"}]}
    result = wrapper.put_records("s", [(b"d1", "k1"), (b"d2", "k2")])
    assert result == [{"SequenceNumber": "1"}]
    boto3_client.put_records.assert_called_once_with(
        StreamName="s",
        Records=[
            {"Data": b"d1", "PartitionKey": "k1"},
            {"Data": b"d2", "PartitionKey": "k2"},
        ],
    )


def test_increase_stream_retention_period(wrapper, boto3_client):
    wrapper.increase_stream_retention_period("s", 48)
    boto3_client.increase_stream_retention_period.assert_called_once_with(StreamName="s", RetentionPeriodHours=48)


def test_decrease_stream_retention_period(wrapper, boto3_client):
    wrapper.decrease_stream_retention_period("s", 24)
    boto3_client.decrease_stream_retention_period.assert_called_once_with(StreamName="s", RetentionPeriodHours=24)


def test_enable_enhanced_monitoring(wrapper, boto3_client):
    wrapper.enable_enhanced_monitoring("s", ["IncomingBytes"])
    boto3_client.enable_enhanced_monitoring.assert_called_once_with(StreamName="s", ShardLevelMetrics=["IncomingBytes"])


def test_disable_enhanced_monitoring(wrapper, boto3_client):
    wrapper.disable_enhanced_monitoring("s", ["IncomingBytes"])
    boto3_client.disable_enhanced_monitoring.assert_called_once_with(
        StreamName="s", ShardLevelMetrics=["IncomingBytes"]
    )


def test_start_stream_encryption(wrapper, boto3_client):
    wrapper.start_stream_encryption("s", "key-id")
    boto3_client.start_stream_encryption.assert_called_once_with(StreamName="s", EncryptionType="KMS", KeyId="key-id")


def test_stop_stream_encryption(wrapper, boto3_client):
    wrapper.stop_stream_encryption("s", "key-id")
    boto3_client.stop_stream_encryption.assert_called_once_with(StreamName="s", EncryptionType="KMS", KeyId="key-id")


def test_register_stream_consumer(wrapper, boto3_client):
    boto3_client.register_stream_consumer.return_value = {"Consumer": {"ConsumerARN": "carn"}}
    assert wrapper.register_stream_consumer("sarn", "c") == "carn"


def test_deregister_stream_consumer(wrapper, boto3_client):
    wrapper.deregister_stream_consumer("sarn", "c")
    boto3_client.deregister_stream_consumer.assert_called_once_with(StreamARN="sarn", ConsumerName="c")


def test_describe_stream_consumer(wrapper, boto3_client):
    boto3_client.describe_stream_consumer.return_value = {"ConsumerDescription": {"x": 1}}
    assert wrapper.describe_stream_consumer("sarn", "c") == {"x": 1}


def test_list_stream_consumers(wrapper, boto3_client):
    boto3_client.list_stream_consumers.return_value = {"Consumers": [{"name": "c"}]}
    assert wrapper.list_stream_consumers("sarn") == [{"name": "c"}]


def test_add_tags_to_stream(wrapper, boto3_client):
    wrapper.add_tags_to_stream("s", {"k": "v"})
    boto3_client.add_tags_to_stream.assert_called_once_with(StreamName="s", Tags={"k": "v"})


def test_remove_tags_from_stream(wrapper, boto3_client):
    wrapper.remove_tags_from_stream("s", ["k"])
    boto3_client.remove_tags_from_stream.assert_called_once_with(StreamName="s", TagKeys=["k"])


def test_list_tags_for_stream(wrapper, boto3_client):
    boto3_client.list_tags_for_stream.return_value = {"Tags": [{"Key": "k", "Value": "v"}]}
    assert wrapper.list_tags_for_stream("s") == [{"Key": "k", "Value": "v"}]
