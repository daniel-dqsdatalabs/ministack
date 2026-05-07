import json
from unittest.mock import MagicMock

import pytest

from wrappers.s3 import S3Wrapper


@pytest.fixture
def wrapper(boto3_client):
    return S3Wrapper()


# Buckets


def test_create_bucket(wrapper, boto3_client):
    wrapper.create_bucket("b")
    boto3_client.create_bucket.assert_called_once_with(Bucket="b")


def test_delete_bucket(wrapper, boto3_client):
    wrapper.delete_bucket("b")
    boto3_client.delete_bucket.assert_called_once_with(Bucket="b")


def test_list_buckets(wrapper, boto3_client):
    boto3_client.list_buckets.return_value = {"Buckets": [{"Name": "b"}]}
    assert wrapper.list_buckets() == [{"Name": "b"}]


def test_head_bucket(wrapper, boto3_client):
    boto3_client.head_bucket.return_value = {}
    assert wrapper.head_bucket("b") == {}


def test_get_bucket_location(wrapper, boto3_client):
    boto3_client.get_bucket_location.return_value = {"LocationConstraint": "us-west-2"}
    assert wrapper.get_bucket_location("b") == "us-west-2"


# Objects


def test_put_object(wrapper, boto3_client):
    wrapper.put_object("b", "k", b"data")
    boto3_client.put_object.assert_called_once_with(Bucket="b", Key="k", Body=b"data")


def test_get_object(wrapper, boto3_client):
    body = MagicMock()
    body.read.return_value = b"data"
    boto3_client.get_object.return_value = {"Body": body}
    assert wrapper.get_object("b", "k") == b"data"


def test_head_object(wrapper, boto3_client):
    boto3_client.head_object.return_value = {"ContentLength": 4}
    assert wrapper.head_object("b", "k") == {"ContentLength": 4}


def test_delete_object(wrapper, boto3_client):
    wrapper.delete_object("b", "k")
    boto3_client.delete_object.assert_called_once_with(Bucket="b", Key="k")


def test_delete_objects(wrapper, boto3_client):
    boto3_client.delete_objects.return_value = {"Deleted": [{"Key": "k"}]}
    assert wrapper.delete_objects("b", ["k"]) == [{"Key": "k"}]


def test_copy_object(wrapper, boto3_client):
    wrapper.copy_object("b", "k", "src-b", "src-k")
    boto3_client.copy_object.assert_called_once_with(
        Bucket="b", Key="k", CopySource={"Bucket": "src-b", "Key": "src-k"}
    )


def test_list_objects(wrapper, boto3_client):
    boto3_client.list_objects.return_value = {"Contents": [{"Key": "k"}]}
    assert wrapper.list_objects("b") == [{"Key": "k"}]


def test_list_objects_v2(wrapper, boto3_client):
    boto3_client.list_objects_v2.return_value = {"Contents": [{"Key": "k"}]}
    assert wrapper.list_objects_v2("b") == [{"Key": "k"}]


def test_list_object_versions(wrapper, boto3_client):
    boto3_client.list_object_versions.return_value = {"Versions": [{"Key": "k"}]}
    assert wrapper.list_object_versions("b") == {"Versions": [{"Key": "k"}]}


# Object tagging / retention / legal hold


def test_put_object_tagging(wrapper, boto3_client):
    wrapper.put_object_tagging("b", "k", {"k": "v"})
    boto3_client.put_object_tagging.assert_called_once_with(
        Bucket="b", Key="k", Tagging={"TagSet": [{"Key": "k", "Value": "v"}]}
    )


def test_get_object_tagging(wrapper, boto3_client):
    boto3_client.get_object_tagging.return_value = {"TagSet": [{"Key": "k", "Value": "v"}]}
    assert wrapper.get_object_tagging("b", "k") == [{"Key": "k", "Value": "v"}]


def test_delete_object_tagging(wrapper, boto3_client):
    wrapper.delete_object_tagging("b", "k")
    boto3_client.delete_object_tagging.assert_called_once_with(Bucket="b", Key="k")


def test_put_object_retention(wrapper, boto3_client):
    wrapper.put_object_retention("b", "k", "GOVERNANCE", "2030-01-01")
    boto3_client.put_object_retention.assert_called_once_with(
        Bucket="b", Key="k", Retention={"Mode": "GOVERNANCE", "RetainUntilDate": "2030-01-01"}
    )


def test_get_object_retention(wrapper, boto3_client):
    boto3_client.get_object_retention.return_value = {"Retention": {"Mode": "GOVERNANCE"}}
    assert wrapper.get_object_retention("b", "k") == {"Mode": "GOVERNANCE"}


def test_put_object_legal_hold(wrapper, boto3_client):
    wrapper.put_object_legal_hold("b", "k", True)
    boto3_client.put_object_legal_hold.assert_called_once_with(Bucket="b", Key="k", LegalHold={"Status": "ON"})


def test_get_object_legal_hold(wrapper, boto3_client):
    boto3_client.get_object_legal_hold.return_value = {"LegalHold": {"Status": "ON"}}
    assert wrapper.get_object_legal_hold("b", "k") == "ON"


# Multipart


def test_create_multipart_upload(wrapper, boto3_client):
    boto3_client.create_multipart_upload.return_value = {"UploadId": "u1"}
    assert wrapper.create_multipart_upload("b", "k") == "u1"


def test_upload_part(wrapper, boto3_client):
    boto3_client.upload_part.return_value = {"ETag": "etag"}
    assert wrapper.upload_part("b", "k", "u1", 1, b"data") == "etag"


def test_upload_part_copy(wrapper, boto3_client):
    boto3_client.upload_part_copy.return_value = {"CopyPartResult": {"ETag": "etag"}}
    assert wrapper.upload_part_copy("b", "k", "u1", 1, "src-b", "src-k") == "etag"


def test_complete_multipart_upload(wrapper, boto3_client):
    boto3_client.complete_multipart_upload.return_value = {"ETag": "etag"}
    result = wrapper.complete_multipart_upload("b", "k", "u1", [(1, "etag1")])
    assert result == "etag"
    kwargs = boto3_client.complete_multipart_upload.call_args.kwargs
    assert kwargs["MultipartUpload"] == {"Parts": [{"PartNumber": 1, "ETag": "etag1"}]}


def test_abort_multipart_upload(wrapper, boto3_client):
    wrapper.abort_multipart_upload("b", "k", "u1")
    boto3_client.abort_multipart_upload.assert_called_once_with(Bucket="b", Key="k", UploadId="u1")


def test_list_multipart_uploads(wrapper, boto3_client):
    boto3_client.list_multipart_uploads.return_value = {"Uploads": [{"UploadId": "u1"}]}
    assert wrapper.list_multipart_uploads("b") == [{"UploadId": "u1"}]


def test_list_parts(wrapper, boto3_client):
    boto3_client.list_parts.return_value = {"Parts": [{"PartNumber": 1}]}
    assert wrapper.list_parts("b", "k", "u1") == [{"PartNumber": 1}]


# Bucket policy


def test_put_bucket_policy(wrapper, boto3_client):
    wrapper.put_bucket_policy("b", {"Version": "2012-10-17"})
    kwargs = boto3_client.put_bucket_policy.call_args.kwargs
    assert json.loads(kwargs["Policy"]) == {"Version": "2012-10-17"}


def test_get_bucket_policy(wrapper, boto3_client):
    boto3_client.get_bucket_policy.return_value = {"Policy": '{"Version": "2012-10-17"}'}
    assert wrapper.get_bucket_policy("b") == {"Version": "2012-10-17"}


def test_delete_bucket_policy(wrapper, boto3_client):
    wrapper.delete_bucket_policy("b")
    boto3_client.delete_bucket_policy.assert_called_once_with(Bucket="b")


# Versioning


def test_put_bucket_versioning(wrapper, boto3_client):
    wrapper.put_bucket_versioning("b", True)
    boto3_client.put_bucket_versioning.assert_called_once_with(
        Bucket="b", VersioningConfiguration={"Status": "Enabled"}
    )


def test_get_bucket_versioning(wrapper, boto3_client):
    boto3_client.get_bucket_versioning.return_value = {"Status": "Enabled"}
    assert wrapper.get_bucket_versioning("b") == "Enabled"


# Encryption


def test_put_bucket_encryption(wrapper, boto3_client):
    wrapper.put_bucket_encryption("b")
    boto3_client.put_bucket_encryption.assert_called_once_with(
        Bucket="b",
        ServerSideEncryptionConfiguration={
            "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]
        },
    )


def test_get_bucket_encryption(wrapper, boto3_client):
    boto3_client.get_bucket_encryption.return_value = {"ServerSideEncryptionConfiguration": {"Rules": []}}
    assert wrapper.get_bucket_encryption("b") == {"Rules": []}


def test_delete_bucket_encryption(wrapper, boto3_client):
    wrapper.delete_bucket_encryption("b")
    boto3_client.delete_bucket_encryption.assert_called_once_with(Bucket="b")


# Lifecycle


def test_put_bucket_lifecycle(wrapper, boto3_client):
    wrapper.put_bucket_lifecycle("b", [{"ID": "r"}])
    boto3_client.put_bucket_lifecycle.assert_called_once_with(
        Bucket="b", LifecycleConfiguration={"Rules": [{"ID": "r"}]}
    )


def test_get_bucket_lifecycle(wrapper, boto3_client):
    boto3_client.get_bucket_lifecycle.return_value = {"Rules": [{"ID": "r"}]}
    assert wrapper.get_bucket_lifecycle("b") == [{"ID": "r"}]


def test_delete_bucket_lifecycle(wrapper, boto3_client):
    wrapper.delete_bucket_lifecycle("b")
    boto3_client.delete_bucket_lifecycle.assert_called_once_with(Bucket="b")


# CORS


def test_put_bucket_cors(wrapper, boto3_client):
    wrapper.put_bucket_cors("b", [{"AllowedMethods": ["GET"]}])
    boto3_client.put_bucket_cors.assert_called_once_with(
        Bucket="b", CORSConfiguration={"CORSRules": [{"AllowedMethods": ["GET"]}]}
    )


def test_get_bucket_cors(wrapper, boto3_client):
    boto3_client.get_bucket_cors.return_value = {"CORSRules": [{"AllowedMethods": ["GET"]}]}
    assert wrapper.get_bucket_cors("b") == [{"AllowedMethods": ["GET"]}]


def test_delete_bucket_cors(wrapper, boto3_client):
    wrapper.delete_bucket_cors("b")
    boto3_client.delete_bucket_cors.assert_called_once_with(Bucket="b")


# ACL


def test_put_bucket_acl(wrapper, boto3_client):
    wrapper.put_bucket_acl("b", "private")
    boto3_client.put_bucket_acl.assert_called_once_with(Bucket="b", ACL="private")


def test_get_bucket_acl(wrapper, boto3_client):
    boto3_client.get_bucket_acl.return_value = {"Owner": {}}
    assert wrapper.get_bucket_acl("b") == {"Owner": {}}


# Tagging


def test_put_bucket_tagging(wrapper, boto3_client):
    wrapper.put_bucket_tagging("b", {"k": "v"})
    boto3_client.put_bucket_tagging.assert_called_once_with(
        Bucket="b", Tagging={"TagSet": [{"Key": "k", "Value": "v"}]}
    )


def test_get_bucket_tagging(wrapper, boto3_client):
    boto3_client.get_bucket_tagging.return_value = {"TagSet": [{"Key": "k", "Value": "v"}]}
    assert wrapper.get_bucket_tagging("b") == [{"Key": "k", "Value": "v"}]


def test_delete_bucket_tagging(wrapper, boto3_client):
    wrapper.delete_bucket_tagging("b")
    boto3_client.delete_bucket_tagging.assert_called_once_with(Bucket="b")


# Notification


def test_put_bucket_notification(wrapper, boto3_client):
    wrapper.put_bucket_notification("b", {"TopicConfigurations": []})
    boto3_client.put_bucket_notification_configuration.assert_called_once_with(
        Bucket="b", NotificationConfiguration={"TopicConfigurations": []}
    )


def test_get_bucket_notification(wrapper, boto3_client):
    boto3_client.get_bucket_notification_configuration.return_value = {"TopicConfigurations": []}
    assert wrapper.get_bucket_notification("b") == {"TopicConfigurations": []}


# Logging


def test_put_bucket_logging(wrapper, boto3_client):
    wrapper.put_bucket_logging("b", {"LoggingEnabled": {"TargetBucket": "logs"}})
    boto3_client.put_bucket_logging.assert_called_once_with(
        Bucket="b", BucketLoggingStatus={"LoggingEnabled": {"TargetBucket": "logs"}}
    )


def test_get_bucket_logging(wrapper, boto3_client):
    boto3_client.get_bucket_logging.return_value = {"LoggingEnabled": {"TargetBucket": "logs"}}
    assert wrapper.get_bucket_logging("b") == {"TargetBucket": "logs"}


# Accelerate


def test_put_bucket_accelerate(wrapper, boto3_client):
    wrapper.put_bucket_accelerate("b", True)
    boto3_client.put_bucket_accelerate_configuration.assert_called_once_with(
        Bucket="b", AccelerateConfiguration={"Status": "Enabled"}
    )


def test_get_bucket_accelerate(wrapper, boto3_client):
    boto3_client.get_bucket_accelerate_configuration.return_value = {"Status": "Enabled"}
    assert wrapper.get_bucket_accelerate("b") == "Enabled"


# Request payment


def test_put_bucket_request_payment(wrapper, boto3_client):
    wrapper.put_bucket_request_payment("b", "Requester")
    boto3_client.put_bucket_request_payment.assert_called_once_with(
        Bucket="b", RequestPaymentConfiguration={"Payer": "Requester"}
    )


def test_get_bucket_request_payment(wrapper, boto3_client):
    boto3_client.get_bucket_request_payment.return_value = {"Payer": "Requester"}
    assert wrapper.get_bucket_request_payment("b") == "Requester"


# Website


def test_put_bucket_website(wrapper, boto3_client):
    wrapper.put_bucket_website("b", {"IndexDocument": {"Suffix": "index.html"}})
    boto3_client.put_bucket_website.assert_called_once_with(
        Bucket="b", WebsiteConfiguration={"IndexDocument": {"Suffix": "index.html"}}
    )


def test_get_bucket_website(wrapper, boto3_client):
    boto3_client.get_bucket_website.return_value = {"IndexDocument": {"Suffix": "index.html"}}
    assert wrapper.get_bucket_website("b") == {"IndexDocument": {"Suffix": "index.html"}}


def test_delete_bucket_website(wrapper, boto3_client):
    wrapper.delete_bucket_website("b")
    boto3_client.delete_bucket_website.assert_called_once_with(Bucket="b")


# Object lock


def test_put_object_lock_configuration(wrapper, boto3_client):
    wrapper.put_object_lock_configuration("b", {"ObjectLockEnabled": "Enabled"})
    boto3_client.put_object_lock_configuration.assert_called_once_with(
        Bucket="b", ObjectLockConfiguration={"ObjectLockEnabled": "Enabled"}
    )


def test_get_object_lock_configuration(wrapper, boto3_client):
    boto3_client.get_object_lock_configuration.return_value = {
        "ObjectLockConfiguration": {"ObjectLockEnabled": "Enabled"}
    }
    assert wrapper.get_object_lock_configuration("b") == {"ObjectLockEnabled": "Enabled"}


# Replication


def test_put_bucket_replication(wrapper, boto3_client):
    wrapper.put_bucket_replication("b", "arn:r", [{"ID": "rule"}])
    boto3_client.put_bucket_replication.assert_called_once_with(
        Bucket="b", ReplicationConfiguration={"Role": "arn:r", "Rules": [{"ID": "rule"}]}
    )


def test_get_bucket_replication(wrapper, boto3_client):
    boto3_client.get_bucket_replication.return_value = {"ReplicationConfiguration": {"Role": "arn:r"}}
    assert wrapper.get_bucket_replication("b") == {"Role": "arn:r"}


def test_delete_bucket_replication(wrapper, boto3_client):
    wrapper.delete_bucket_replication("b")
    boto3_client.delete_bucket_replication.assert_called_once_with(Bucket="b")


# Ownership controls


def test_put_bucket_ownership_controls(wrapper, boto3_client):
    wrapper.put_bucket_ownership_controls("b", [{"ObjectOwnership": "BucketOwnerEnforced"}])
    boto3_client.put_bucket_ownership_controls.assert_called_once_with(
        Bucket="b", OwnershipControls={"Rules": [{"ObjectOwnership": "BucketOwnerEnforced"}]}
    )


def test_get_bucket_ownership_controls(wrapper, boto3_client):
    boto3_client.get_bucket_ownership_controls.return_value = {
        "OwnershipControls": {"Rules": [{"ObjectOwnership": "BucketOwnerEnforced"}]}
    }
    assert wrapper.get_bucket_ownership_controls("b") == [{"ObjectOwnership": "BucketOwnerEnforced"}]


def test_delete_bucket_ownership_controls(wrapper, boto3_client):
    wrapper.delete_bucket_ownership_controls("b")
    boto3_client.delete_bucket_ownership_controls.assert_called_once_with(Bucket="b")


# Public access block


def test_put_public_access_block(wrapper, boto3_client):
    wrapper.put_public_access_block("b", {"BlockPublicAcls": True})
    boto3_client.put_public_access_block.assert_called_once_with(
        Bucket="b", PublicAccessBlockConfiguration={"BlockPublicAcls": True}
    )


def test_get_public_access_block(wrapper, boto3_client):
    boto3_client.get_public_access_block.return_value = {"PublicAccessBlockConfiguration": {"BlockPublicAcls": True}}
    assert wrapper.get_public_access_block("b") == {"BlockPublicAcls": True}


def test_delete_public_access_block(wrapper, boto3_client):
    wrapper.delete_public_access_block("b")
    boto3_client.delete_public_access_block.assert_called_once_with(Bucket="b")
