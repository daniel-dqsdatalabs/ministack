from unittest.mock import MagicMock

import pytest


@pytest.fixture
def boto3_client(mocker):
    """Replace Client.build_client with a MagicMock so wrappers receive a fake boto3 client."""

    fake = MagicMock()
    mocker.patch("common.utils.Client.build_client", return_value=fake)
    return fake
