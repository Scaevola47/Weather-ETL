import pandas as pd
import extract
from transform import transform_weather
import pytest

def sample_day():
    return {
        'datetime': '2026-06-15',
        'hours': [{
            'datetime': '13:00:00', 'temp': 2.5, 'windspeed': 10.0,
            'humidity': 80.0, 'pressure': 1012.0, 
            'conditions': 'Cloudy', 'extra': 'ignored',

        }]
    }

@pytest.mark.parametrize('payload', [
    {},
    {'days': []},
    {'days': [{'datetime': '2026-06-15'}]},
    {'days': [{'datetime': '2026-06-15', 'hours': []}]},
])

def test_transform_builds_expected_row():
    raw = pd.DataFrame(sample_day()['hours'])
    raw['date'] = '2026-06-15'

    result = transform_weather(raw, 'Gdansk')

    assert list(result.columns) == [
        'datetime', 'temp', 'windspeed', 'humidity',
        'pressure', 'conditions', 'city'
    ]

    assert result.loc[0, 'datetime'] == pd.Timestamp('2026-06-15 13:00')
    assert result.loc[0, 'city'] == 'Gdansk'
    assert raw.loc [0, 'datetime'] == '13:00:00'

def test_extract_hour_data(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {'days': [sample_day()]}

    monkeypatch.setattr(extract.requests, 'get', lambda *args, **kwargs: FakeResponse())

    result = extract.extract_weather('Gdansk')

    assert len(result) == 1
    assert result.loc[0, 'date'] == '2026-06-15'

def test_no_hour_data(monkeypatch, payload):
    class FakeResponse:
            def raise_for_status(self):
                pass
    
            def json(self):
                return payload

    monkeypatch.setattr(extract.requests, 'get', lambda *args, **kwargs: FakeResponse())

    with pytest.raises(ValueError, match='No hourly data'):
        extract.extract_weather('Gdansk')