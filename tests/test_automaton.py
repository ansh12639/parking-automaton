import pytest

from src.parking_automaton import ParkingAutomaton


def test_initial_state_empty():
    lot = ParkingAutomaton(3)
    assert lot.state == "empty"
    assert lot.occupied == 0
    assert lot.spots_remaining == 3


def test_arrivals_until_full_and_reject_extra():
    lot = ParkingAutomaton(2)
    assert lot.arrive() is True
    assert lot.state == "available"
    assert lot.arrive() is True
    assert lot.state == "full"
    assert lot.arrive() is False  # would exceed capacity


def test_departures_until_empty_and_reject_extra():
    lot = ParkingAutomaton(2)
    lot.arrive(); lot.arrive()
    assert lot.state == "full"
    assert lot.depart() is True
    assert lot.state == "available"
    assert lot.depart() is True
    assert lot.state == "empty"
    assert lot.depart() is False  # would go below zero


def test_invalid_arguments():
    with pytest.raises(ValueError):
        ParkingAutomaton(0)
    lot = ParkingAutomaton(1)
    with pytest.raises(ValueError):
        lot.arrive(0)
    with pytest.raises(ValueError):
        lot.depart(0)
