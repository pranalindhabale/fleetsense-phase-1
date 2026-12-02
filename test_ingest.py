
from ingest import MONTHS, get_month_url


def test_months_count():
    assert len(MONTHS) == 12


def test_month_format():
    for month in MONTHS:
        assert len(month) == 7
        assert month[4] == "-"
        assert 1 <= int(month[5:7]) <= 12


def test_month_url():
    url = get_month_url(MONTHS[0])
    assert url.endswith(f"yellow_tripdata_{MONTHS[0]}.parquet")


def test_all_months_are_unique():
    assert len(MONTHS) == len(set(MONTHS))
