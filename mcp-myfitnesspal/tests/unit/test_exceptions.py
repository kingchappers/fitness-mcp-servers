import pytest

from mcp_myfitnesspal.exceptions import MFPShapeError, scrape_guard, validate_day_shape


def test_mfp_shape_error_is_exception() -> None:
    err = MFPShapeError("test")
    assert isinstance(err, Exception)


def test_validate_day_shape_passes_valid_object() -> None:
    class FakeDay:
        meals = []
        totals = {}
        goals = {}

    validate_day_shape(FakeDay(), "2026-02-25")  # should not raise


def test_validate_day_shape_raises_on_missing_attr() -> None:
    class BrokenDay:
        meals = []
        # missing totals and goals

    with pytest.raises(MFPShapeError, match="totals"):
        validate_day_shape(BrokenDay(), "2026-02-25")


def test_validate_day_shape_error_message_mentions_mfp() -> None:
    class BrokenDay:
        pass

    with pytest.raises(MFPShapeError, match="MyFitnessPal"):
        validate_day_shape(BrokenDay(), "2026-02-25")


def test_scrape_guard_passes_through_on_success() -> None:
    with scrape_guard("weight log"):
        value = 1
    assert value == 1


@pytest.mark.parametrize("exc", [KeyError("dehydratedState"), TypeError("x"), IndexError("x")])
def test_scrape_guard_converts_parse_failures_to_shape_error(exc: Exception) -> None:
    with pytest.raises(MFPShapeError, match="weight log"):
        with scrape_guard("weight log"):
            raise exc


def test_scrape_guard_message_names_both_causes_and_fix() -> None:
    with pytest.raises(MFPShapeError) as info:
        with scrape_guard("weight log"):
            raise KeyError("dehydratedState")
    message = str(info.value)
    assert "expired" in message
    assert "login.py" in message
    assert "python-myfitnesspal" in message
    assert "dehydratedState" in message


def test_scrape_guard_does_not_swallow_unrelated_errors() -> None:
    with pytest.raises(ValueError):
        with scrape_guard("weight log"):
            raise ValueError("bad date")
