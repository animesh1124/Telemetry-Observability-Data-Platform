from telemetry.utils import get_time_window, safe_json_loads


def test_get_time_window_returns_start_before_end():
    start, end = get_time_window(15)
    assert start < end


def test_safe_json_loads_accepts_list_payload():
    result = safe_json_loads('[{"metric_name":"x","value":1}]')
    assert isinstance(result, list)
    assert result[0]["metric_name"] == "x"
