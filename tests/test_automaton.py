import pytest
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.parking_automaton import ParkingAutomaton, ParkedVehicle


def test_initial_state_empty():
    lot = ParkingAutomaton(3)
    assert lot.state == "empty"
    assert lot.occupied == 0
    assert lot.spots_remaining == 3
    assert lot.total_revenue == 0.0


def test_arrivals_until_full_and_reject_extra():
    lot = ParkingAutomaton(2)
    id1 = lot.arrive("car")
    assert id1 is not None
    assert lot.state == "available"
    assert lot.occupied == 1
    id2 = lot.arrive("car")
    assert id2 is not None
    assert lot.state == "full"
    assert lot.occupied == 2
    id3 = lot.arrive("car")
    assert id3 is None  # lot is full


def test_departures_and_fees():
    lot = ParkingAutomaton(2)
    id1 = lot.arrive("car")
    id2 = lot.arrive("truck")
    assert lot.occupied == 2

    # Simulate time passage for fee calculation
    vehicle = lot.get_vehicle_info(id1)
    vehicle.arrival_time = datetime.now() - timedelta(hours=2)  # 2 hours ago

    fee = lot.depart(id1)
    assert fee == 4.0  # 2 hours * $2/hour for car
    assert lot.occupied == 1
    assert lot.total_revenue == 4.0

    # Depart second vehicle
    vehicle2 = lot.get_vehicle_info(id2)
    vehicle2.arrival_time = datetime.now() - timedelta(hours=1)  # 1 hour ago
    fee2 = lot.depart(id2)
    assert fee2 == 3.0  # 1 hour * $3/hour for truck
    assert lot.occupied == 0
    assert lot.total_revenue == 7.0


def test_vehicle_types_and_rates():
    lot = ParkingAutomaton(3)
    id1 = lot.arrive("car")  # $2/hour
    id2 = lot.arrive("truck")  # $3/hour
    id3 = lot.arrive("motorcycle")  # $1/hour

    # Set arrival times
    vehicles = lot.list_parked_vehicles()
    for v in vehicles:
        v.arrival_time = datetime.now() - timedelta(hours=1)

    # Depart and check fees
    fee_car = lot.depart(id1)
    fee_truck = lot.depart(id2)
    fee_motorcycle = lot.depart(id3)

    assert fee_car == 2.0
    assert fee_truck == 3.0
    assert fee_motorcycle == 1.0
    assert lot.total_revenue == 6.0


def test_invalid_arguments():
    with pytest.raises(ValueError):
        ParkingAutomaton(0)
    lot = ParkingAutomaton(1)
    with pytest.raises(ValueError):
        lot.arrive("invalid_type")


def test_vehicle_info():
    lot = ParkingAutomaton(1)
    id1 = lot.arrive("car")
    vehicle = lot.get_vehicle_info(id1)
    assert vehicle.vehicle_id == id1
    assert vehicle.vehicle_type == "car"
    assert vehicle.spot_number == 1

    # After departure, info should be gone
    lot.depart(id1)
    assert lot.get_vehicle_info(id1) is None
