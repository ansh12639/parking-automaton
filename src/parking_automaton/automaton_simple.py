from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Optional, List, Union
import uuid


@dataclass
class ParkedVehicle:
    """Represents a parked vehicle with details."""
    vehicle_id: str
    vehicle_type: str
    license_plate: Optional[str] = None
    rfid_tag: Optional[str] = None
    arrival_time: datetime = field(default_factory=datetime.now)
    spot_number: int = 0


class ParkingAutomaton:
    """A simple parking lot automaton with finite capacity.

    States are derived from occupancy:
      - "empty": occupied == 0
      - "full": occupied == capacity
      - "available": otherwise
    """

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self.occupied = 0
        self.spots_remaining = capacity
        self.state = "empty"
        self.total_revenue = 0.0
        self._parked_vehicles: Dict[str, ParkedVehicle] = {}
        self._fee_rates = {
            "car": 2.0,
            "truck": 3.0,
            "motorcycle": 1.0
        }

    def arrive(self, *args) -> Union[bool, Optional[str]]:
        if not args:
            n = 1
            if self.occupied + n > self.capacity:
                return False
            self.occupied += n
            self.spots_remaining -= n
            self.state = "full" if self.occupied == self.capacity else "available"
            return True
        arg = args[0]
        if isinstance(arg, int):
            n = arg
            if n <= 0:
                raise ValueError("n must be positive")
            if self.occupied + n > self.capacity:
                return False
            self.occupied += n
            self.spots_remaining -= n
            self.state = "full" if self.occupied == self.capacity else "available"
            return True
        elif isinstance(arg, str):
            vehicle_type = arg
            if vehicle_type not in self._fee_rates:
                raise ValueError(f"Unsupported vehicle type: {vehicle_type}")
            if self.occupied >= self.capacity:
                return None
            vehicle_id = str(uuid.uuid4())[:8]
            vehicle = ParkedVehicle(
                vehicle_id=vehicle_id,
                vehicle_type=vehicle_type,
                arrival_time=datetime.now(),
                spot_number=self.occupied + 1
            )
            self._parked_vehicles[vehicle_id] = vehicle
            self.occupied += 1
            self.spots_remaining -= 1
            self.state = "full" if self.occupied == self.capacity else "available"
            return vehicle_id
        else:
            raise ValueError("Invalid argument")

    def depart(self, *args) -> Union[bool, Optional[float]]:
        if not args:
            n = 1
            if self.occupied - n < 0:
                return False
            self.occupied -= n
            self.spots_remaining += n
            self.state = "empty" if self.occupied == 0 else "available"
            return True
        arg = args[0]
        if isinstance(arg, int):
            n = arg
            if n <= 0:
                raise ValueError("n must be positive")
            if self.occupied - n < 0:
                return False
            self.occupied -= n
            self.spots_remaining += n
            self.state = "empty" if self.occupied == 0 else "available"
            return True
        elif isinstance(arg, str):
            vehicle_id = arg
            if vehicle_id not in self._parked_vehicles:
                return None
            vehicle = self._parked_vehicles.pop(vehicle_id)
            duration_hours = (datetime.now() - vehicle.arrival_time).total_seconds() / 3600
            fee = round(duration_hours * self._fee_rates[vehicle.vehicle_type], 2)
            self.total_revenue += fee
            self.occupied -= 1
            self.spots_remaining += 1
            self.state = "empty" if self.occupied == 0 else "available"
            return fee
        else:
            raise ValueError("Invalid argument")

    def get_vehicle_info(self, vehicle_id: str) -> Optional[ParkedVehicle]:
        """Get information about a parked vehicle."""
        return self._parked_vehicles.get(vehicle_id)

    def list_parked_vehicles(self) -> List[ParkedVehicle]:
        """List all currently parked vehicles."""
        return list(self._parked_vehicles.values())
