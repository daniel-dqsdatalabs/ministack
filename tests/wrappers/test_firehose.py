import pytest

from wrappers.firehose import FirehoseWrapper


@pytest.fixture
def wrapper(boto3_client):
    return FirehoseWrapper()


def test_create_delivery_stream(wrapper, boto3_client):
    boto3_client.create_delivery_stream.return_value = {"DeliveryStreamARN": "arn:s"}
    assert wrapper.create_delivery_stream("s", {"S3DestinationConfiguration": {}}) == "arn:s"


def test_delete_delivery_stream(wrapper, boto3_client):
    wrapper.delete_delivery_stream("s")
    boto3_client.delete_delivery_stream.assert_called_once_with(DeliveryStreamName="s")


def test_describe_delivery_stream(wrapper, boto3_client):
    boto3_client.describe_delivery_stream.return_value = {"DeliveryStreamDescription": {"x": 1}}
    assert wrapper.describe_delivery_stream("s") == {"x": 1}


def test_list_delivery_streams(wrapper, boto3_client):
    boto3_client.list_delivery_streams.return_value = {"DeliveryStreamNames": ["s1"]}
    assert wrapper.list_delivery_streams() == ["s1"]


def test_put_record(wrapper, boto3_client):
    boto3_client.put_record.return_value = {"RecordId": "r1"}
    assert wrapper.put_record("s", b"data") == "r1"
    boto3_client.put_record.assert_called_once_with(DeliveryStreamName="s", Record={"Data": b"data"})


def test_put_record_batch(wrapper, boto3_client):
    boto3_client.put_record_batch.return_value = {"RequestResponses": [{"RecordId": "r1"}]}
    result = wrapper.put_record_batch("s", [b"d1", b"d2"])
    assert result == [{"RecordId": "r1"}]
    boto3_client.put_record_batch.assert_called_once_with(
        DeliveryStreamName="s",
        Records=[{"Data": b"d1"}, {"Data": b"d2"}],
    )


def test_update_destination(wrapper, boto3_client):
    wrapper.update_destination("s", "v1", "d1", {"S3DestinationUpdate": {}})
    kwargs = boto3_client.update_destination.call_args.kwargs
    assert kwargs["DeliveryStreamName"] == "s"
    assert kwargs["CurrentDeliveryStreamVersionId"] == "v1"
    assert kwargs["DestinationId"] == "d1"


def test_start_delivery_stream_encryption(wrapper, boto3_client):
    wrapper.start_delivery_stream_encryption("s")
    boto3_client.start_delivery_stream_encryption.assert_called_once_with(
        DeliveryStreamName="s",
        DeliveryStreamEncryptionConfigurationInput={"KeyType": "AWS_OWNED_CMK"},
    )


def test_stop_delivery_stream_encryption(wrapper, boto3_client):
    wrapper.stop_delivery_stream_encryption("s")
    boto3_client.stop_delivery_stream_encryption.assert_called_once_with(DeliveryStreamName="s")


def test_tag_delivery_stream(wrapper, boto3_client):
    wrapper.tag_delivery_stream("s", {"k": "v"})
    boto3_client.tag_delivery_stream.assert_called_once_with(DeliveryStreamName="s", Tags=[{"Key": "k", "Value": "v"}])


def test_untag_delivery_stream(wrapper, boto3_client):
    wrapper.untag_delivery_stream("s", ["k"])
    boto3_client.untag_delivery_stream.assert_called_once_with(DeliveryStreamName="s", TagKeys=["k"])


def test_list_tags_for_delivery_stream(wrapper, boto3_client):
    boto3_client.list_tags_for_delivery_stream.return_value = {"Tags": [{"Key": "k", "Value": "v"}]}
    assert wrapper.list_tags_for_delivery_stream("s") == [{"Key": "k", "Value": "v"}]
