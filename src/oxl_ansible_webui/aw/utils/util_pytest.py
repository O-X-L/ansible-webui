from datetime import datetime

from pytz import utc
from pytz import timezone as pytz_timezone


def test_datetime_from_db_none(monkeypatch):
    from aw.utils.util import datetime_from_db

    monkeypatch.setenv('AW_TIMEZONE', 'Europe/Paris')
    assert datetime_from_db(None) is None


def test_datetime_from_db_naive_utc(monkeypatch):
    from aw.utils.util import datetime_from_db

    monkeypatch.setenv('AW_TIMEZONE', 'Europe/Paris')
    tz = pytz_timezone('Europe/Paris')

    result = datetime_from_db(datetime(2026, 6, 1, 11, 14, 30))
    assert result == tz.localize(datetime(2026, 6, 1, 13, 14, 30))


def test_datetime_from_db_aware_utc(monkeypatch):
    from aw.utils.util import datetime_from_db

    monkeypatch.setenv('AW_TIMEZONE', 'Europe/Paris')
    tz = pytz_timezone('Europe/Paris')

    result = datetime_from_db(datetime(2026, 6, 1, 11, 14, 30, tzinfo=utc))
    assert result == tz.localize(datetime(2026, 6, 1, 13, 14, 30))


def test_datetime_from_db_aware_local(monkeypatch):
    from aw.utils.util import datetime_from_db

    monkeypatch.setenv('AW_TIMEZONE', 'Europe/Paris')
    tz = pytz_timezone('Europe/Paris')

    result = datetime_from_db(tz.localize(datetime(2026, 6, 1, 13, 14, 30)))
    assert result == tz.localize(datetime(2026, 6, 1, 13, 14, 30))


def test_datetime_from_db_str(monkeypatch):
    from aw.utils.util import datetime_from_db_str

    monkeypatch.setenv('AW_TIMEZONE', 'Europe/Paris')
    tz = pytz_timezone('Europe/Paris')

    assert datetime_from_db_str(datetime(2026, 6, 1, 11, 14, 30)) == '2026-06-01 13:14:30'
    assert datetime_from_db_str(datetime(2026, 6, 1, 11, 14, 30, tzinfo=utc)) == '2026-06-01 13:14:30'
    assert datetime_from_db_str(tz.localize(datetime(2026, 6, 1, 13, 14, 30))) == '2026-06-01 13:14:30'
    assert datetime_from_db_str(None) == ''
