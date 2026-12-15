"""Starter tests for the weather module.

These tests deliberately cover only ordinary examples. They show how pytest works,
but they are not a sufficient test suite for the specification in SPECIFICATION.md.
"""
import pytest
from weather import (
    average_temperature,
    filter_by_temperature,
    hottest_measurement,
    parse_measurement,
    parse_time,
)


def test_parse_time_regular_time():
    assert parse_time("14:21") == 861


def test_parse_measurement_regular_line():
    assert parse_measurement("Köln;14:21;21.7") == ("Köln", 861, 21.7)


def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5)
    ]


def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)

# zusaätzliche
@pytest.mark.parametrize("text, erwartet", [("00:00", 0), ("23:59", 1439), ("9:05", 545), ("09:05", 545), ("9:5", 545)])
def test_parse_time_valid(text, erwartet):
    assert parse_time(text) == erwartet


@pytest.mark.parametrize("text", ["24:00", "12:60", "abc", "12-30", "12:30:00", "", ":", "12:", ":30", "-1:30"])
def test_parse_time_invalid(text):
    with pytest.raises(ValueError):
        parse_time(text)



@pytest.mark.parametrize("line", [123, 21.7, None, ["Köln", "14:21", "21.7"], ("Köln", 861, 21.7), b"Koeln;14:21;21.7"])
def test_parse_measurement_is_string(line):
    with pytest.raises(ValueError):
            parse_measurement(line)

@pytest.mark.parametrize("line",["", "Köln", "Köln;14:21", "Köln;14:21;21.7;x", "Köln;14:21;21.7;", "Köln;14:21;21.7;;", ";Köln;14:21;21.7"])
def test_part_is_three_filds_devided_by_semicolon(line):
    with pytest.raises(ValueError):
        parse_measurement(line)

#- Führende und nachfolgende Leerzeichen der drei Felder werden entfernt.
@pytest.mark.parametrize("line, erwartet",[
    (" Köln ;14:21;21.7", ("Köln", 861, 21.7)),
    ("Köln; 14:21 ;21.7", ("Köln", 861, 21.7)),
    ("Köln;14:21; 21.7 ", ("Köln", 861, 21.7)),
    ("  Köln  ;  14:21  ;  21.7  ", ("Köln", 861, 21.7)), 
    (" Köln ; 14:21 ; 21.7 ", ("Köln", 861, 21.7)),    
    ("Bad Honnef;14:21;21.7", ("Bad Honnef", 861, 21.7))])
def test_part_is_stripped(line, erwartet):
    assert parse_measurement(line) == erwartet


#- Der Stadtname darf nach dem Entfernen von Leerzeichen nicht leer sein.
#- Die Uhrzeit wird nach den Regeln von `parse_time()` verarbeitet.
#- Die Temperatur wird mit `float(...)` in eine Fließkommazahl umgewandelt.
#- Kann die Temperatur nicht als `float` interpretiert werden, wird `ValueError` ausgelöst.
#- Es findet keine zusätzliche meteorologische Plausibilitätsprüfung der Temperatur statt.
