import logging
from typing import Any

from common.utils import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GlueWrapper:
    """Wrapper for the basic operations of Glue on Ministack."""

    def __init__(self) -> None:
        self._client: Any = Client().build_client("glue")

    # --- Databases ---

    def create_database(self, database_input: dict[str, Any]) -> None:
        """Create a Glue database. database_input must include at least 'Name'."""

        self._client.create_database(DatabaseInput=database_input)
        logger.info(f"[ok] database created: {database_input.get('Name')}")

    def delete_database(self, name: str) -> None:
        """Delete a database by name."""

        self._client.delete_database(Name=name)
        logger.info(f"[ok] database deleted: {name}")

    def get_database(self, name: str) -> dict[str, Any]:
        """Get a database by name."""

        response = self._client.get_database(Name=name)
        database: dict[str, Any] = response.get("Database", {})
        logger.info(f"[ok] database fetched: {name}")
        return database

    def get_databases(self) -> list[dict[str, Any]]:
        """List all databases."""

        response = self._client.get_databases()
        databases: list[dict[str, Any]] = response.get("DatabaseList", [])
        logger.info(f"[ok] databases listed ({len(databases)} found)")
        return databases

    def update_database(self, name: str, database_input: dict[str, Any]) -> None:
        """Update a database."""

        self._client.update_database(Name=name, DatabaseInput=database_input)
        logger.info(f"[ok] database updated: {name}")

    # --- Tables ---

    def create_table(self, database_name: str, table_input: dict[str, Any]) -> None:
        """Create a table in a database."""

        self._client.create_table(DatabaseName=database_name, TableInput=table_input)
        logger.info(f"[ok] table created: {database_name}.{table_input.get('Name')}")

    def delete_table(self, database_name: str, name: str) -> None:
        """Delete a table."""

        self._client.delete_table(DatabaseName=database_name, Name=name)
        logger.info(f"[ok] table deleted: {database_name}.{name}")

    def get_table(self, database_name: str, name: str) -> dict[str, Any]:
        """Get a table."""

        response = self._client.get_table(DatabaseName=database_name, Name=name)
        table: dict[str, Any] = response.get("Table", {})
        logger.info(f"[ok] table fetched: {database_name}.{name}")
        return table

    def get_tables(self, database_name: str) -> list[dict[str, Any]]:
        """List tables in a database."""

        response = self._client.get_tables(DatabaseName=database_name)
        tables: list[dict[str, Any]] = response.get("TableList", [])
        logger.info(f"[ok] tables listed: {database_name} ({len(tables)} found)")
        return tables

    def update_table(self, database_name: str, table_input: dict[str, Any]) -> None:
        """Update a table."""

        self._client.update_table(DatabaseName=database_name, TableInput=table_input)
        logger.info(f"[ok] table updated: {database_name}.{table_input.get('Name')}")

    def batch_delete_table(
        self, database_name: str, table_names: list[str]
    ) -> list[dict[str, Any]]:
        """Delete multiple tables in a single call. Returns errors per table, if any."""

        response = self._client.batch_delete_table(
            DatabaseName=database_name, TablesToDelete=table_names
        )
        errors: list[dict[str, Any]] = response.get("Errors", [])
        logger.info(f"[ok] tables batch deleted: {database_name} ({len(table_names)} requested, {len(errors)} errors)")
        return errors

    # --- Partitions ---

    def create_partition(
        self, database_name: str, table_name: str, partition_input: dict[str, Any]
    ) -> None:
        """Create a partition in a table."""

        self._client.create_partition(
            DatabaseName=database_name,
            TableName=table_name,
            PartitionInput=partition_input,
        )
        logger.info(f"[ok] partition created: {database_name}.{table_name}")

    def delete_partition(
        self, database_name: str, table_name: str, partition_values: list[str]
    ) -> None:
        """Delete a partition by its values."""

        self._client.delete_partition(
            DatabaseName=database_name,
            TableName=table_name,
            PartitionValues=partition_values,
        )
        logger.info(f"[ok] partition deleted: {database_name}.{table_name} {partition_values}")

    def get_partition(
        self, database_name: str, table_name: str, partition_values: list[str]
    ) -> dict[str, Any]:
        """Get a partition by its values."""

        response = self._client.get_partition(
            DatabaseName=database_name,
            TableName=table_name,
            PartitionValues=partition_values,
        )
        partition: dict[str, Any] = response.get("Partition", {})
        logger.info(f"[ok] partition fetched: {database_name}.{table_name} {partition_values}")
        return partition

    def get_partitions(self, database_name: str, table_name: str) -> list[dict[str, Any]]:
        """List partitions of a table."""

        response = self._client.get_partitions(DatabaseName=database_name, TableName=table_name)
        partitions: list[dict[str, Any]] = response.get("Partitions", [])
        logger.info(f"[ok] partitions listed: {database_name}.{table_name} ({len(partitions)} found)")
        return partitions

    def batch_create_partition(
        self,
        database_name: str,
        table_name: str,
        partition_inputs: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Create multiple partitions in a single call. Returns errors per partition, if any."""

        response = self._client.batch_create_partition(
            DatabaseName=database_name,
            TableName=table_name,
            PartitionInputList=partition_inputs,
        )
        errors: list[dict[str, Any]] = response.get("Errors", [])
        logger.info(f"[ok] partitions batch created: {database_name}.{table_name} ({len(partition_inputs)} requested, {len(errors)} errors)")
        return errors

    def batch_get_partition(
        self,
        database_name: str,
        table_name: str,
        partitions_to_get: list[list[str]],
    ) -> list[dict[str, Any]]:
        """Get multiple partitions by their value lists."""

        response = self._client.batch_get_partition(
            DatabaseName=database_name,
            TableName=table_name,
            PartitionsToGet=[{"Values": v} for v in partitions_to_get],
        )
        partitions: list[dict[str, Any]] = response.get("Partitions", [])
        logger.info(f"[ok] partitions batch fetched: {database_name}.{table_name} ({len(partitions)} found)")
        return partitions

    def create_partition_index(
        self,
        database_name: str,
        table_name: str,
        partition_index: dict[str, Any],
    ) -> None:
        """Create a partition index on a table."""

        self._client.create_partition_index(
            DatabaseName=database_name,
            TableName=table_name,
            PartitionIndex=partition_index,
        )
        logger.info(f"[ok] partition index created: {database_name}.{table_name}")

    def get_partition_indexes(
        self, database_name: str, table_name: str
    ) -> list[dict[str, Any]]:
        """List partition indexes of a table."""

        response = self._client.get_partition_indexes(
            DatabaseName=database_name, TableName=table_name
        )
        indexes: list[dict[str, Any]] = response.get("PartitionIndexDescriptorList", [])
        logger.info(f"[ok] partition indexes listed: {database_name}.{table_name} ({len(indexes)} found)")
        return indexes

    # --- Connections ---

    def create_connection(self, connection_input: dict[str, Any]) -> None:
        """Create a Glue connection."""

        self._client.create_connection(ConnectionInput=connection_input)
        logger.info(f"[ok] connection created: {connection_input.get('Name')}")

    def delete_connection(self, name: str) -> None:
        """Delete a connection."""

        self._client.delete_connection(ConnectionName=name)
        logger.info(f"[ok] connection deleted: {name}")

    def get_connection(self, name: str) -> dict[str, Any]:
        """Get a connection."""

        response = self._client.get_connection(Name=name)
        connection: dict[str, Any] = response.get("Connection", {})
        logger.info(f"[ok] connection fetched: {name}")
        return connection

    def get_connections(self) -> list[dict[str, Any]]:
        """List connections."""

        response = self._client.get_connections()
        connections: list[dict[str, Any]] = response.get("ConnectionList", [])
        logger.info(f"[ok] connections listed ({len(connections)} found)")
        return connections

    # --- Crawlers ---

    def create_crawler(
        self,
        name: str,
        role: str,
        database_name: str,
        targets: dict[str, Any],
        schedule: str = "",
    ) -> None:
        """Create a crawler."""

        kwargs: dict[str, Any] = {
            "Name": name,
            "Role": role,
            "DatabaseName": database_name,
            "Targets": targets,
        }
        if schedule:
            kwargs["Schedule"] = schedule
        self._client.create_crawler(**kwargs)
        logger.info(f"[ok] crawler created: {name}")

    def delete_crawler(self, name: str) -> None:
        """Delete a crawler."""

        self._client.delete_crawler(Name=name)
        logger.info(f"[ok] crawler deleted: {name}")

    def get_crawler(self, name: str) -> dict[str, Any]:
        """Get a crawler."""

        response = self._client.get_crawler(Name=name)
        crawler: dict[str, Any] = response.get("Crawler", {})
        logger.info(f"[ok] crawler fetched: {name}")
        return crawler

    def get_crawlers(self) -> list[dict[str, Any]]:
        """List crawlers."""

        response = self._client.get_crawlers()
        crawlers: list[dict[str, Any]] = response.get("Crawlers", [])
        logger.info(f"[ok] crawlers listed ({len(crawlers)} found)")
        return crawlers

    def update_crawler(self, name: str, configuration: dict[str, Any]) -> None:
        """Update a crawler. Configuration overrides existing fields."""

        self._client.update_crawler(Name=name, **configuration)
        logger.info(f"[ok] crawler updated: {name}")

    def start_crawler(self, name: str) -> None:
        """Start a crawler run."""

        self._client.start_crawler(Name=name)
        logger.info(f"[ok] crawler started: {name}")

    def stop_crawler(self, name: str) -> None:
        """Stop a running crawler."""

        self._client.stop_crawler(Name=name)
        logger.info(f"[ok] crawler stopped: {name}")

    def get_crawler_metrics(self, crawler_names: list[str]) -> list[dict[str, Any]]:
        """Get metrics for a list of crawlers."""

        response = self._client.get_crawler_metrics(CrawlerNameList=crawler_names)
        metrics: list[dict[str, Any]] = response.get("CrawlerMetricsList", [])
        logger.info(f"[ok] crawler metrics fetched ({len(metrics)} entries)")
        return metrics

    # --- Jobs ---

    def create_job(
        self,
        name: str,
        role: str,
        command: dict[str, Any],
        default_arguments: dict[str, str] | None = None,
        max_capacity: float = 0,
    ) -> str:
        """Create a Glue job and return its name."""

        kwargs: dict[str, Any] = {"Name": name, "Role": role, "Command": command}
        if default_arguments:
            kwargs["DefaultArguments"] = default_arguments
        if max_capacity:
            kwargs["MaxCapacity"] = max_capacity
        response = self._client.create_job(**kwargs)
        job_name: str = response.get("Name", name)
        logger.info(f"[ok] job created: {job_name}")
        return job_name

    def delete_job(self, name: str) -> None:
        """Delete a job."""

        self._client.delete_job(JobName=name)
        logger.info(f"[ok] job deleted: {name}")

    def get_job(self, name: str) -> dict[str, Any]:
        """Get a job."""

        response = self._client.get_job(JobName=name)
        job: dict[str, Any] = response.get("Job", {})
        logger.info(f"[ok] job fetched: {name}")
        return job

    def get_jobs(self) -> list[dict[str, Any]]:
        """List jobs."""

        response = self._client.get_jobs()
        jobs: list[dict[str, Any]] = response.get("Jobs", [])
        logger.info(f"[ok] jobs listed ({len(jobs)} found)")
        return jobs

    def update_job(self, name: str, job_update: dict[str, Any]) -> None:
        """Update a job."""

        self._client.update_job(JobName=name, JobUpdate=job_update)
        logger.info(f"[ok] job updated: {name}")

    def start_job_run(
        self, name: str, arguments: dict[str, str] | None = None
    ) -> str:
        """Start a job run and return its run id."""

        kwargs: dict[str, Any] = {"JobName": name}
        if arguments:
            kwargs["Arguments"] = arguments
        response = self._client.start_job_run(**kwargs)
        run_id: str = response["JobRunId"]
        logger.info(f"[ok] job run started: {name} -> {run_id}")
        return run_id

    def get_job_run(self, name: str, run_id: str) -> dict[str, Any]:
        """Get a specific job run."""

        response = self._client.get_job_run(JobName=name, RunId=run_id)
        run: dict[str, Any] = response.get("JobRun", {})
        logger.info(f"[ok] job run fetched: {name}/{run_id}")
        return run

    def get_job_runs(self, name: str) -> list[dict[str, Any]]:
        """List runs of a job."""

        response = self._client.get_job_runs(JobName=name)
        runs: list[dict[str, Any]] = response.get("JobRuns", [])
        logger.info(f"[ok] job runs listed: {name} ({len(runs)} found)")
        return runs

    def batch_stop_job_run(self, name: str, run_ids: list[str]) -> list[dict[str, Any]]:
        """Stop multiple job runs."""

        response = self._client.batch_stop_job_run(JobName=name, JobRunIds=run_ids)
        successful: list[dict[str, Any]] = response.get("SuccessfulSubmissions", [])
        logger.info(f"[ok] job runs stop submitted: {name} ({len(successful)}/{len(run_ids)})")
        return successful

    # --- Security configurations ---

    def create_security_configuration(
        self, name: str, encryption_configuration: dict[str, Any]
    ) -> str:
        """Create a security configuration."""

        response = self._client.create_security_configuration(
            Name=name, EncryptionConfiguration=encryption_configuration
        )
        created: str = response.get("Name", name)
        logger.info(f"[ok] security configuration created: {created}")
        return created

    def delete_security_configuration(self, name: str) -> None:
        """Delete a security configuration."""

        self._client.delete_security_configuration(Name=name)
        logger.info(f"[ok] security configuration deleted: {name}")

    def get_security_configuration(self, name: str) -> dict[str, Any]:
        """Get a security configuration."""

        response = self._client.get_security_configuration(Name=name)
        config: dict[str, Any] = response.get("SecurityConfiguration", {})
        logger.info(f"[ok] security configuration fetched: {name}")
        return config

    def get_security_configurations(self) -> list[dict[str, Any]]:
        """List security configurations."""

        response = self._client.get_security_configurations()
        configs: list[dict[str, Any]] = response.get("SecurityConfigurations", [])
        logger.info(f"[ok] security configurations listed ({len(configs)} found)")
        return configs

    # --- Classifiers ---

    def create_classifier(self, classifier_definition: dict[str, Any]) -> None:
        """Create a classifier. Pass one of GrokClassifier/JsonClassifier/XMLClassifier/CsvClassifier."""

        self._client.create_classifier(**classifier_definition)
        logger.info("[ok] classifier created")

    def delete_classifier(self, name: str) -> None:
        """Delete a classifier."""

        self._client.delete_classifier(Name=name)
        logger.info(f"[ok] classifier deleted: {name}")

    def get_classifier(self, name: str) -> dict[str, Any]:
        """Get a classifier."""

        response = self._client.get_classifier(Name=name)
        classifier: dict[str, Any] = response.get("Classifier", {})
        logger.info(f"[ok] classifier fetched: {name}")
        return classifier

    def get_classifiers(self) -> list[dict[str, Any]]:
        """List classifiers."""

        response = self._client.get_classifiers()
        classifiers: list[dict[str, Any]] = response.get("Classifiers", [])
        logger.info(f"[ok] classifiers listed ({len(classifiers)} found)")
        return classifiers

    # --- Triggers ---

    def create_trigger(
        self,
        name: str,
        type: str,
        actions: list[dict[str, Any]],
        schedule: str = "",
        predicate: dict[str, Any] | None = None,
        workflow_name: str = "",
        start_on_creation: bool = False,
    ) -> str:
        """Create a trigger. Returns the trigger name."""

        kwargs: dict[str, Any] = {
            "Name": name,
            "Type": type,
            "Actions": actions,
            "StartOnCreation": start_on_creation,
        }
        if schedule:
            kwargs["Schedule"] = schedule
        if predicate:
            kwargs["Predicate"] = predicate
        if workflow_name:
            kwargs["WorkflowName"] = workflow_name
        response = self._client.create_trigger(**kwargs)
        created: str = response.get("Name", name)
        logger.info(f"[ok] trigger created: {created}")
        return created

    def delete_trigger(self, name: str) -> None:
        """Delete a trigger."""

        self._client.delete_trigger(Name=name)
        logger.info(f"[ok] trigger deleted: {name}")

    def get_trigger(self, name: str) -> dict[str, Any]:
        """Get a trigger."""

        response = self._client.get_trigger(Name=name)
        trigger: dict[str, Any] = response.get("Trigger", {})
        logger.info(f"[ok] trigger fetched: {name}")
        return trigger

    def update_trigger(self, name: str, trigger_update: dict[str, Any]) -> dict[str, Any]:
        """Update a trigger."""

        response = self._client.update_trigger(Name=name, TriggerUpdate=trigger_update)
        trigger: dict[str, Any] = response.get("Trigger", {})
        logger.info(f"[ok] trigger updated: {name}")
        return trigger

    def start_trigger(self, name: str) -> None:
        """Start a trigger."""

        self._client.start_trigger(Name=name)
        logger.info(f"[ok] trigger started: {name}")

    def stop_trigger(self, name: str) -> None:
        """Stop a trigger."""

        self._client.stop_trigger(Name=name)
        logger.info(f"[ok] trigger stopped: {name}")

    def list_triggers(self) -> list[str]:
        """List trigger names."""

        response = self._client.list_triggers()
        names: list[str] = response.get("TriggerNames", [])
        logger.info(f"[ok] triggers listed ({len(names)} found)")
        return names

    def batch_get_triggers(self, names: list[str]) -> list[dict[str, Any]]:
        """Get multiple triggers in a single call."""

        response = self._client.batch_get_triggers(TriggerNames=names)
        triggers: list[dict[str, Any]] = response.get("Triggers", [])
        logger.info(f"[ok] triggers batch fetched ({len(triggers)}/{len(names)})")
        return triggers

    def get_triggers(self) -> list[dict[str, Any]]:
        """List triggers with full details."""

        response = self._client.get_triggers()
        triggers: list[dict[str, Any]] = response.get("Triggers", [])
        logger.info(f"[ok] triggers fetched ({len(triggers)} found)")
        return triggers

    # --- Workflows ---

    def create_workflow(
        self,
        name: str,
        description: str = "",
        default_run_properties: dict[str, str] | None = None,
    ) -> str:
        """Create a workflow."""

        kwargs: dict[str, Any] = {"Name": name}
        if description:
            kwargs["Description"] = description
        if default_run_properties:
            kwargs["DefaultRunProperties"] = default_run_properties
        response = self._client.create_workflow(**kwargs)
        created: str = response.get("Name", name)
        logger.info(f"[ok] workflow created: {created}")
        return created

    def delete_workflow(self, name: str) -> None:
        """Delete a workflow."""

        self._client.delete_workflow(Name=name)
        logger.info(f"[ok] workflow deleted: {name}")

    def get_workflow(self, name: str) -> dict[str, Any]:
        """Get a workflow."""

        response = self._client.get_workflow(Name=name)
        workflow: dict[str, Any] = response.get("Workflow", {})
        logger.info(f"[ok] workflow fetched: {name}")
        return workflow

    def update_workflow(
        self,
        name: str,
        description: str = "",
        default_run_properties: dict[str, str] | None = None,
    ) -> None:
        """Update a workflow."""

        kwargs: dict[str, Any] = {"Name": name}
        if description:
            kwargs["Description"] = description
        if default_run_properties:
            kwargs["DefaultRunProperties"] = default_run_properties
        self._client.update_workflow(**kwargs)
        logger.info(f"[ok] workflow updated: {name}")

    def start_workflow_run(self, name: str) -> str:
        """Start a workflow run and return the run id."""

        response = self._client.start_workflow_run(Name=name)
        run_id: str = response["RunId"]
        logger.info(f"[ok] workflow run started: {name} -> {run_id}")
        return run_id

    # --- Tags ---

    def tag_resource(self, resource_arn: str, tags: dict[str, str]) -> None:
        """Attach tags to a Glue resource."""

        self._client.tag_resource(ResourceArn=resource_arn, TagsToAdd=tags)
        logger.info(f"[ok] resource tagged: {resource_arn} ({len(tags)} tags)")

    def untag_resource(self, resource_arn: str, tag_keys: list[str]) -> None:
        """Remove tags from a Glue resource."""

        self._client.untag_resource(ResourceArn=resource_arn, TagsToRemove=tag_keys)
        logger.info(f"[ok] resource untagged: {resource_arn} ({len(tag_keys)} keys)")

    def get_tags(self, resource_arn: str) -> dict[str, str]:
        """Get tags attached to a Glue resource."""

        response = self._client.get_tags(ResourceArn=resource_arn)
        tags: dict[str, str] = response.get("Tags", {})
        logger.info(f"[ok] resource tags fetched: {resource_arn} ({len(tags)} found)")
        return tags
