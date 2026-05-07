import pytest

from wrappers.glue import GlueWrapper


@pytest.fixture
def wrapper(boto3_client):
    return GlueWrapper()


# Databases


def test_create_database(wrapper, boto3_client):
    wrapper.create_database({"Name": "db"})
    boto3_client.create_database.assert_called_once_with(DatabaseInput={"Name": "db"})


def test_delete_database(wrapper, boto3_client):
    wrapper.delete_database("db")
    boto3_client.delete_database.assert_called_once_with(Name="db")


def test_get_database(wrapper, boto3_client):
    boto3_client.get_database.return_value = {"Database": {"Name": "db"}}
    assert wrapper.get_database("db") == {"Name": "db"}


def test_get_databases(wrapper, boto3_client):
    boto3_client.get_databases.return_value = {"DatabaseList": [{"Name": "db"}]}
    assert wrapper.get_databases() == [{"Name": "db"}]


def test_update_database(wrapper, boto3_client):
    wrapper.update_database("db", {"Name": "db", "Description": "x"})
    boto3_client.update_database.assert_called_once_with(Name="db", DatabaseInput={"Name": "db", "Description": "x"})


# Tables


def test_create_table(wrapper, boto3_client):
    wrapper.create_table("db", {"Name": "t"})
    boto3_client.create_table.assert_called_once_with(DatabaseName="db", TableInput={"Name": "t"})


def test_delete_table(wrapper, boto3_client):
    wrapper.delete_table("db", "t")
    boto3_client.delete_table.assert_called_once_with(DatabaseName="db", Name="t")


def test_get_table(wrapper, boto3_client):
    boto3_client.get_table.return_value = {"Table": {"Name": "t"}}
    assert wrapper.get_table("db", "t") == {"Name": "t"}


def test_get_tables(wrapper, boto3_client):
    boto3_client.get_tables.return_value = {"TableList": [{"Name": "t"}]}
    assert wrapper.get_tables("db") == [{"Name": "t"}]


def test_update_table(wrapper, boto3_client):
    wrapper.update_table("db", {"Name": "t"})
    boto3_client.update_table.assert_called_once_with(DatabaseName="db", TableInput={"Name": "t"})


def test_batch_delete_table(wrapper, boto3_client):
    boto3_client.batch_delete_table.return_value = {"Errors": []}
    assert wrapper.batch_delete_table("db", ["t1", "t2"]) == []


# Partitions


def test_create_partition(wrapper, boto3_client):
    wrapper.create_partition("db", "t", {"Values": ["x"]})
    boto3_client.create_partition.assert_called_once_with(
        DatabaseName="db", TableName="t", PartitionInput={"Values": ["x"]}
    )


def test_delete_partition(wrapper, boto3_client):
    wrapper.delete_partition("db", "t", ["x"])
    boto3_client.delete_partition.assert_called_once_with(DatabaseName="db", TableName="t", PartitionValues=["x"])


def test_get_partition(wrapper, boto3_client):
    boto3_client.get_partition.return_value = {"Partition": {"Values": ["x"]}}
    assert wrapper.get_partition("db", "t", ["x"]) == {"Values": ["x"]}


def test_get_partitions(wrapper, boto3_client):
    boto3_client.get_partitions.return_value = {"Partitions": [{"Values": ["x"]}]}
    assert wrapper.get_partitions("db", "t") == [{"Values": ["x"]}]


def test_batch_create_partition(wrapper, boto3_client):
    boto3_client.batch_create_partition.return_value = {"Errors": []}
    assert wrapper.batch_create_partition("db", "t", [{"Values": ["x"]}]) == []


def test_batch_get_partition(wrapper, boto3_client):
    boto3_client.batch_get_partition.return_value = {"Partitions": [{"Values": ["x"]}]}
    result = wrapper.batch_get_partition("db", "t", [["x"]])
    assert result == [{"Values": ["x"]}]
    boto3_client.batch_get_partition.assert_called_once_with(
        DatabaseName="db", TableName="t", PartitionsToGet=[{"Values": ["x"]}]
    )


def test_create_partition_index(wrapper, boto3_client):
    wrapper.create_partition_index("db", "t", {"IndexName": "idx", "Keys": ["x"]})
    boto3_client.create_partition_index.assert_called_once()


def test_get_partition_indexes(wrapper, boto3_client):
    boto3_client.get_partition_indexes.return_value = {"PartitionIndexDescriptorList": [{"IndexName": "idx"}]}
    assert wrapper.get_partition_indexes("db", "t") == [{"IndexName": "idx"}]


# Connections


def test_create_connection(wrapper, boto3_client):
    wrapper.create_connection({"Name": "c"})
    boto3_client.create_connection.assert_called_once_with(ConnectionInput={"Name": "c"})


def test_delete_connection(wrapper, boto3_client):
    wrapper.delete_connection("c")
    boto3_client.delete_connection.assert_called_once_with(ConnectionName="c")


def test_get_connection(wrapper, boto3_client):
    boto3_client.get_connection.return_value = {"Connection": {"Name": "c"}}
    assert wrapper.get_connection("c") == {"Name": "c"}


def test_get_connections(wrapper, boto3_client):
    boto3_client.get_connections.return_value = {"ConnectionList": [{"Name": "c"}]}
    assert wrapper.get_connections() == [{"Name": "c"}]


# Crawlers


def test_create_crawler(wrapper, boto3_client):
    wrapper.create_crawler("c", "arn:r", "db", {"S3Targets": []})
    boto3_client.create_crawler.assert_called_once_with(
        Name="c", Role="arn:r", DatabaseName="db", Targets={"S3Targets": []}
    )


def test_delete_crawler(wrapper, boto3_client):
    wrapper.delete_crawler("c")
    boto3_client.delete_crawler.assert_called_once_with(Name="c")


def test_get_crawler(wrapper, boto3_client):
    boto3_client.get_crawler.return_value = {"Crawler": {"Name": "c"}}
    assert wrapper.get_crawler("c") == {"Name": "c"}


def test_get_crawlers(wrapper, boto3_client):
    boto3_client.get_crawlers.return_value = {"Crawlers": [{"Name": "c"}]}
    assert wrapper.get_crawlers() == [{"Name": "c"}]


def test_update_crawler(wrapper, boto3_client):
    wrapper.update_crawler("c", {"Description": "x"})
    boto3_client.update_crawler.assert_called_once_with(Name="c", Description="x")


def test_start_crawler(wrapper, boto3_client):
    wrapper.start_crawler("c")
    boto3_client.start_crawler.assert_called_once_with(Name="c")


def test_stop_crawler(wrapper, boto3_client):
    wrapper.stop_crawler("c")
    boto3_client.stop_crawler.assert_called_once_with(Name="c")


def test_get_crawler_metrics(wrapper, boto3_client):
    boto3_client.get_crawler_metrics.return_value = {"CrawlerMetricsList": [{"CrawlerName": "c"}]}
    assert wrapper.get_crawler_metrics(["c"]) == [{"CrawlerName": "c"}]


# Jobs


def test_create_job(wrapper, boto3_client):
    boto3_client.create_job.return_value = {"Name": "j"}
    assert wrapper.create_job("j", "arn:r", {"Name": "glueetl"}) == "j"


def test_delete_job(wrapper, boto3_client):
    wrapper.delete_job("j")
    boto3_client.delete_job.assert_called_once_with(JobName="j")


def test_get_job(wrapper, boto3_client):
    boto3_client.get_job.return_value = {"Job": {"Name": "j"}}
    assert wrapper.get_job("j") == {"Name": "j"}


def test_get_jobs(wrapper, boto3_client):
    boto3_client.get_jobs.return_value = {"Jobs": [{"Name": "j"}]}
    assert wrapper.get_jobs() == [{"Name": "j"}]


def test_update_job(wrapper, boto3_client):
    wrapper.update_job("j", {"Role": "arn:r"})
    boto3_client.update_job.assert_called_once_with(JobName="j", JobUpdate={"Role": "arn:r"})


def test_start_job_run(wrapper, boto3_client):
    boto3_client.start_job_run.return_value = {"JobRunId": "run1"}
    assert wrapper.start_job_run("j") == "run1"


def test_get_job_run(wrapper, boto3_client):
    boto3_client.get_job_run.return_value = {"JobRun": {"Id": "run1"}}
    assert wrapper.get_job_run("j", "run1") == {"Id": "run1"}


def test_get_job_runs(wrapper, boto3_client):
    boto3_client.get_job_runs.return_value = {"JobRuns": [{"Id": "run1"}]}
    assert wrapper.get_job_runs("j") == [{"Id": "run1"}]


def test_batch_stop_job_run(wrapper, boto3_client):
    boto3_client.batch_stop_job_run.return_value = {"SuccessfulSubmissions": [{"JobRunId": "run1"}]}
    assert wrapper.batch_stop_job_run("j", ["run1"]) == [{"JobRunId": "run1"}]


# Security configurations


def test_create_security_configuration(wrapper, boto3_client):
    boto3_client.create_security_configuration.return_value = {"Name": "sc"}
    assert wrapper.create_security_configuration("sc", {"S3Encryption": []}) == "sc"


def test_delete_security_configuration(wrapper, boto3_client):
    wrapper.delete_security_configuration("sc")
    boto3_client.delete_security_configuration.assert_called_once_with(Name="sc")


def test_get_security_configuration(wrapper, boto3_client):
    boto3_client.get_security_configuration.return_value = {"SecurityConfiguration": {"Name": "sc"}}
    assert wrapper.get_security_configuration("sc") == {"Name": "sc"}


def test_get_security_configurations(wrapper, boto3_client):
    boto3_client.get_security_configurations.return_value = {"SecurityConfigurations": [{"Name": "sc"}]}
    assert wrapper.get_security_configurations() == [{"Name": "sc"}]


# Classifiers


def test_create_classifier(wrapper, boto3_client):
    wrapper.create_classifier({"GrokClassifier": {"Name": "c", "Classification": "x", "GrokPattern": "p"}})
    boto3_client.create_classifier.assert_called_once()


def test_delete_classifier(wrapper, boto3_client):
    wrapper.delete_classifier("c")
    boto3_client.delete_classifier.assert_called_once_with(Name="c")


def test_get_classifier(wrapper, boto3_client):
    boto3_client.get_classifier.return_value = {"Classifier": {"Name": "c"}}
    assert wrapper.get_classifier("c") == {"Name": "c"}


def test_get_classifiers(wrapper, boto3_client):
    boto3_client.get_classifiers.return_value = {"Classifiers": [{"Name": "c"}]}
    assert wrapper.get_classifiers() == [{"Name": "c"}]


# Triggers


def test_create_trigger(wrapper, boto3_client):
    boto3_client.create_trigger.return_value = {"Name": "tr"}
    assert wrapper.create_trigger("tr", "ON_DEMAND", [{"JobName": "j"}]) == "tr"


def test_delete_trigger(wrapper, boto3_client):
    wrapper.delete_trigger("tr")
    boto3_client.delete_trigger.assert_called_once_with(Name="tr")


def test_get_trigger(wrapper, boto3_client):
    boto3_client.get_trigger.return_value = {"Trigger": {"Name": "tr"}}
    assert wrapper.get_trigger("tr") == {"Name": "tr"}


def test_update_trigger(wrapper, boto3_client):
    boto3_client.update_trigger.return_value = {"Trigger": {"Name": "tr"}}
    assert wrapper.update_trigger("tr", {"Schedule": "cron(0 * * * ? *)"}) == {"Name": "tr"}


def test_start_trigger(wrapper, boto3_client):
    wrapper.start_trigger("tr")
    boto3_client.start_trigger.assert_called_once_with(Name="tr")


def test_stop_trigger(wrapper, boto3_client):
    wrapper.stop_trigger("tr")
    boto3_client.stop_trigger.assert_called_once_with(Name="tr")


def test_list_triggers(wrapper, boto3_client):
    boto3_client.list_triggers.return_value = {"TriggerNames": ["tr"]}
    assert wrapper.list_triggers() == ["tr"]


def test_batch_get_triggers(wrapper, boto3_client):
    boto3_client.batch_get_triggers.return_value = {"Triggers": [{"Name": "tr"}]}
    assert wrapper.batch_get_triggers(["tr"]) == [{"Name": "tr"}]


def test_get_triggers(wrapper, boto3_client):
    boto3_client.get_triggers.return_value = {"Triggers": [{"Name": "tr"}]}
    assert wrapper.get_triggers() == [{"Name": "tr"}]


# Workflows


def test_create_workflow(wrapper, boto3_client):
    boto3_client.create_workflow.return_value = {"Name": "wf"}
    assert wrapper.create_workflow("wf") == "wf"


def test_delete_workflow(wrapper, boto3_client):
    wrapper.delete_workflow("wf")
    boto3_client.delete_workflow.assert_called_once_with(Name="wf")


def test_get_workflow(wrapper, boto3_client):
    boto3_client.get_workflow.return_value = {"Workflow": {"Name": "wf"}}
    assert wrapper.get_workflow("wf") == {"Name": "wf"}


def test_update_workflow(wrapper, boto3_client):
    wrapper.update_workflow("wf", description="d")
    boto3_client.update_workflow.assert_called_once_with(Name="wf", Description="d")


def test_start_workflow_run(wrapper, boto3_client):
    boto3_client.start_workflow_run.return_value = {"RunId": "run1"}
    assert wrapper.start_workflow_run("wf") == "run1"


# Tags


def test_tag_resource(wrapper, boto3_client):
    wrapper.tag_resource("arn", {"k": "v"})
    boto3_client.tag_resource.assert_called_once_with(ResourceArn="arn", TagsToAdd={"k": "v"})


def test_untag_resource(wrapper, boto3_client):
    wrapper.untag_resource("arn", ["k"])
    boto3_client.untag_resource.assert_called_once_with(ResourceArn="arn", TagsToRemove=["k"])


def test_get_tags(wrapper, boto3_client):
    boto3_client.get_tags.return_value = {"Tags": {"k": "v"}}
    assert wrapper.get_tags("arn") == {"k": "v"}
