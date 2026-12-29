from datetime import datetime, timedelta

from slots import free_slots


def at(hour, minute=0):
    return datetime(2027, 1, 11, hour, minute)


HOUR = timedelta(hours=1)


def test_empty_day():
    result = free_slots(at(10), at(13), [], HOUR)
    assert result == [at(10), at(10, 30), at(11), at(11, 30), at(12)]


def test_busy_time_is_skipped():
    result = free_slots(at(10), at(13), [(at(11), at(12))], HOUR)
    assert result == [at(10), at(12)]


def test_service_longer_than_day():
    assert free_slots(at(10), at(11), [], timedelta(hours=2)) == []