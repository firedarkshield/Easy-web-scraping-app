import pytest
from app.browser.error_messages import translate_response_status

@pytest.mark.parametrize("status, expected", [
    (200, "OK"),
    (401, "Unauthorized"),
    (403, "Forbidden"),
    (404, "Not Found"),
    (500, "Internal Server Error")
])
def test_translate_not_found(status, expected):
    result = translate_response_status(status=status)
    assert result == expected