from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, cast

import boto3
from botocore.client import BaseClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Client:
    """Client for the Ministack."""

    url: str = "http://localhost:4566"
    region: str = "us-east-1"
    access_key: str = "test"
    secret_key: str = "test"

    def build_client(self, service_name: str) -> BaseClient:
        """Build a low-level client for an arbitrary service name."""

        client = boto3.client(
            cast(Any, service_name),
            endpoint_url=self.url,
            region_name=self.region,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
        )
        return cast(BaseClient, client)
