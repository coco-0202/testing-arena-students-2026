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

# zusätzliche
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
#- Der Stadtname darf nach dem Entfernen von Leerzeichen nicht leer sein.
@pytest.mark.parametrize("line, erwartet",[
    (" Köln ;14:21;21.7", ("Köln", 861, 21.7)),
    ("Köln; 14:21 ;21.7", ("Köln", 861, 21.7)),
    ("Köln;14:21; 21.7 ", ("Köln", 861, 21.7)),
    ("  Köln  ;  14:21  ;  22  ", ("Köln", 861, 22)), 
    (" Köln ; 14:21 ; 21.7 ", ("Köln", 861, 21.7)),    
    ("Bad Honnef;14:21;21.7", ("Bad Honnef", 861, 21.7))])
def test_part_is_stripped(line, erwartet):
    assert parse_measurement(line) == erwartet



#- Die Uhrzeit wird nach den Regeln von `parse_time()` verarbeitet.


#- Die Temperatur wird mit `float(...)` in eine Fließkommazahl umgewandelt.
@pytest.mark.parametrize("temp, erwartet",[
    ("21.7", (21.7)),
    ("-21.7", (-21.7)),
    ("+22.2", (22.2)),
    ("0", (0.0)),
    ("222222222", (222222222.0))]) #- Es findet keine zusätzliche meteorologische Plausibilitätsprüfung der Temperatur statt.
def test_temp_is_float(temp, erwartet):
    result = parse_measurement(f"Köln;14:21;{temp}")
    assert result == ("Köln", 861, erwartet)
    assert isinstance(result[2], float)

#- Kann die Temperatur nicht als `float` interpretiert werden, wird `ValueError` ausgelöst.
@pytest.mark.parametrize("temparature", ["24:00.3", "12.60.50", "15,30", "dreizehn", "1sg", "kalt", "27 °C", "", " "])
def test_parse_measurement_temperture_invalid(temparature):
    with pytest.raises(ValueError):
        parse_measurement(f"Köln;14:21;{temparature}")

#- Die übergebene Liste wird nicht verändert.
#- Doppelte bzw. identische Messungen bleiben doppelt vorhanden.
#- Die Reihenfolge der Messungen bleibt erhalten.
#- Die Grenzen sind **inklusive**: `lower <= temperature <= upper`.
#- Die Reihenfolge der Messungen bleibt erhalten.


def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
        ("Hamburg", 360, 20.0),
        ("München", 500, 15.0),
        ("Düsseldorf", 720, 18.5)
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5), ("Hamburg", 360, 20.0), ("München", 500, 15.0), ("Düsseldorf", 720, 18.5)
    ]

#- Das Ergebnis ist eine neue Liste.
def test_filter_by_temperature_gibt_neue_liste_aus():
    measurements = [("Köln", 600, 10.0)]
    assert filter_by_temperature(measurements, 15.0, 20.0) is not measurements

#- Ist `lower > upper`, wird `ValueError` ausgelöst.
def test_parse_measurement_temperture_invalid():
    with pytest.raises(ValueError):
        assert filter_by_temperature(["München", 500, 15.0], 20, 10)

#- Es werden ausschließlich Messungen berücksichtigt, deren Stadtname exakt `city` entspricht.


def test_average_temparature_city_exakt():
    messungen = [
        ("Düsseldorf", 60, 9),
        ("Duesseldorf", 120, 8.3),
        ("düsseldorf", 720, 17.5),
        ("Düsseldorf", 300, 12),
        ("Düsseldorf", 360, 6),

    ]
    assert average_temperature(messungen, "Düsseldorf") == 9.0
    
#- Gibt es keine Messung für die angegebene Stadt, wird `ValueError` ausgelöst.
def test_average_temperature_keine_messungen():
    messungen = [
        ("Düsseldorf", 60, 9),
        ("München", 120, 8.3),
    ]
    with pytest.raises(ValueError):
        assert average_temperature(messungen, "Köln")
#- Städtenamen werden **case-sensitive** verglichen. `"Köln"` und `"köln"` sind also unterschiedliche Namen.
#- Der Mittelwert wird über alle passenden Messungen gebildet.

#- Die Eingabedaten werden nicht verändert.