import pytest
from unittest.mock import MagicMock, patch
from app.services.zep_tools import ZepToolsService


def test_call_with_retry_error_path():
    # Setup the mock service
    # We mock initialization since we don't need the actual Zep client
    with patch("app.services.zep_tools.Zep"), patch("app.services.zep_tools.Config"):
        service = ZepToolsService()

    # Create a mock function that always raises an exception
    mock_func = MagicMock(side_effect=ValueError("Test Exception"))

    # We want to use a smaller delay to speed up tests, and we can mock time.sleep
    with patch("app.services.zep_tools.time.sleep") as mock_sleep:
        # It should raise the exception after retrying
        with pytest.raises(ValueError, match="Test Exception"):
            service._call_with_retry(
                mock_func, operation_name="test_operation", max_retries=3
            )

        # The function should have been called 3 times
        assert mock_func.call_count == 3
        # time.sleep should be called max_retries - 1 times (2 times)
        assert mock_sleep.call_count == 2
