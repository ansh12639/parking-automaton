# Export SIMPLE automaton as the main ParkingAutomaton
from .automaton_simple import ParkingAutomaton, ParkedVehicle

# Export IoT/Advanced features separately
from .automaton import (
    ParkingAutomaton as IoTParkingAutomaton,
    ParkedVehicle as IoTParkedVehicle,
    SensorEvent,
    VehicleType,
    SpotType,
    Reservation
)

__all__ = [
    # simple system (default)
    "ParkingAutomaton",
    "ParkedVehicle",

    # IoT advanced API
    "IoTParkingAutomaton",
    "IoTParkedVehicle",
    "SensorEvent",
    "VehicleType",
    "SpotType",
    "Reservation",
]
