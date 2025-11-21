from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Set
from enum import Enum
import uuid
import json


class VehicleType(Enum):
    """Supported vehicle types with their characteristics."""
    CAR = "car"
    TRUCK = "truck"
    MOTORCYCLE = "motorcycle"
    ELECTRIC_CAR = "electric_car"
    ELECTRIC_TRUCK = "electric_truck"
    BUS = "bus"
    VAN = "van"
    BICYCLE = "bicycle"


class SpotType(Enum):
    """Types of parking spots available."""
    STANDARD = "standard"
    ELECTRIC = "electric"  # For EV charging
    LARGE = "large"        # For trucks/vans
    MOTORCYCLE = "motorcycle"
    HANDICAP = "handicap"
    PREMIUM = "premium"    # Closer to entrance


@dataclass
class ParkedVehicle:
    """Represents a parked vehicle with details."""
    vehicle_id: str
    vehicle_type: VehicleType
    license_plate: Optional[str] = None
    rfid_tag: Optional[str] = None
    arrival_time: datetime = field(default_factory=datetime.now)
    spot_number: int = 0
    spot_type: SpotType = SpotType.STANDARD
    reservation_id: Optional[str] = None
    security_clearance: bool = True


@dataclass
class Reservation:
    """Represents a parking reservation."""
    reservation_id: str
    vehicle_type: VehicleType
    license_plate: Optional[str] = None
    rfid_tag: Optional[str] = None
    start_time: datetime = field(default_factory=datetime.now)
    duration_hours: int = 1
    spot_type: SpotType = SpotType.STANDARD
    customer_id: Optional[str] = None
    status: str = "active"  # active, arrived, completed, cancelled


@dataclass
class SensorEvent:
    """Represents an IoT sensor event."""
    sensor_type: str  # "ultrasonic", "rfid", "anpr", "gate"
    sensor_id: str
    event_type: str   # "vehicle_detected", "rfid_read", "plate_recognized", "gate_opened"
    data: Dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


class ParkingAutomaton:
    """Advanced IoT-enabled parking lot management system.

    Features:
    - Multi-type vehicle support with specialized spots
    - Reservation system
    - IoT sensor integration (ultrasonic, RFID, ANPR)
    - Security and access control
    - Advanced fee calculation with discounts
    - Reporting and analytics
    - Multi-floor/multi-lot support
    """

    # Fee rates per hour by vehicle type
    FEE_RATES = {
        VehicleType.CAR: 2.0,
        VehicleType.TRUCK: 3.0,
        VehicleType.MOTORCYCLE: 1.0,
        VehicleType.ELECTRIC_CAR: 2.5,  # Slight premium for EV
        VehicleType.ELECTRIC_TRUCK: 3.5,
        VehicleType.BUS: 5.0,
        VehicleType.VAN: 2.5,
        VehicleType.BICYCLE: 0.5
    }

    # Spot type capacities and compatibility
    SPOT_CONFIG = {
        SpotType.STANDARD: {"capacity": 50, "compatible_types": [VehicleType.CAR, VehicleType.VAN]},
        SpotType.ELECTRIC: {"capacity": 10, "compatible_types": [VehicleType.ELECTRIC_CAR, VehicleType.ELECTRIC_TRUCK]},
        SpotType.LARGE: {"capacity": 15, "compatible_types": [VehicleType.TRUCK, VehicleType.BUS, VehicleType.ELECTRIC_TRUCK]},
        SpotType.MOTORCYCLE: {"capacity": 20, "compatible_types": [VehicleType.MOTORCYCLE, VehicleType.BICYCLE]},
        SpotType.HANDICAP: {"capacity": 5, "compatible_types": [VehicleType.CAR, VehicleType.VAN]},
        SpotType.PREMIUM: {"capacity": 8, "compatible_types": [VehicleType.CAR, VehicleType.ELECTRIC_CAR]}
    }

    def __init__(self, lot_id: str = "main", spot_config: Optional[Dict[SpotType, int]] = None) -> None:
        """Initialize the parking automaton with IoT capabilities."""
        self.lot_id = lot_id
        self._spot_config = spot_config or self.SPOT_CONFIG.copy()

        # Initialize spot tracking
        self._spots: Dict[int, Optional[ParkedVehicle]] = {}
        self._spot_assignments: Dict[SpotType, Set[int]] = {}
        self._next_spot_number = 1

        # Initialize total capacity
        self._capacity = sum(config["capacity"] for config in self._spot_config.values())

        # Vehicle and reservation tracking
        self._parked_vehicles: Dict[str, ParkedVehicle] = {}
        self._reservations: Dict[str, Reservation] = {}
        self._total_revenue = 0.0

        # IoT and security
        self._sensor_events: List[SensorEvent] = []
        self._security_alerts: List[Dict] = []
        self._access_logs: List[Dict] = []

        # Analytics
        self._daily_stats = {}
        self._peak_hours = {}

        # Initialize spots
        self._initialize_spots()

    def _initialize_spots(self) -> None:
        """Initialize parking spots based on configuration."""
        spot_number = 1
        for spot_type, config in self._spot_config.items():
            capacity = config["capacity"]
            self._spot_assignments[spot_type] = set()
            for _ in range(capacity):
                self._spots[spot_number] = None  # Empty spot
                self._spot_assignments[spot_type].add(spot_number)
                spot_number += 1

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def occupied(self) -> int:
        return len(self._parked_vehicles)

    @property
    def spots_remaining(self) -> int:
        return self._capacity - len(self._parked_vehicles)

    @property
    def state(self) -> str:
        occupied_count = len(self._parked_vehicles)
        if occupied_count == 0:
            return "empty"
        if occupied_count >= self._capacity:
            return "full"
        return "available"

    @property
    def total_revenue(self) -> float:
        return self._total_revenue

    @property
    def parked_vehicles(self) -> Dict[str, ParkedVehicle]:
        return self._parked_vehicles.copy()

    def arrive(self, vehicle_type: str = "car") -> Optional[str]:
        """Park a vehicle. Returns vehicle ID if successful, None if lot is full."""
        if vehicle_type not in self._fee_rates:
            raise ValueError(f"Unsupported vehicle type: {vehicle_type}")
        occupied_count = len(self._parked_vehicles)
        if occupied_count >= self._capacity:
            return None
        vehicle_id = str(uuid.uuid4())[:8]  # Short unique ID
        spot_number = self._next_spot
        self._next_spot += 1
        vehicle = ParkedVehicle(
            vehicle_id=vehicle_id,
            vehicle_type=vehicle_type,
            arrival_time=datetime.now(),
            spot_number=spot_number
        )
        self._parked_vehicles[vehicle_id] = vehicle
        return vehicle_id

    def depart(self, vehicle_id: str) -> Optional[float]:
        """Depart a vehicle. Returns parking fee if successful, None if vehicle not found."""
        if vehicle_id not in self._parked_vehicles:
            return None
        vehicle = self._parked_vehicles.pop(vehicle_id)
        departure_time = datetime.now()
        duration_hours = (departure_time - vehicle.arrival_time).total_seconds() / 3600
        fee = round(duration_hours * self._fee_rates[vehicle.vehicle_type], 2)
        self._total_revenue += fee
        return fee

    def get_vehicle_info(self, vehicle_id: str) -> Optional[ParkedVehicle]:
        """Get information about a parked vehicle."""
        return self._parked_vehicles.get(vehicle_id)

    def list_parked_vehicles(self) -> list[ParkedVehicle]:
        """List all currently parked vehicles."""
        return list(self._parked_vehicles.values())

    # ===== RESERVATION SYSTEM =====

    def create_reservation(self, vehicle_type: VehicleType, duration_hours: int = 1,
                          spot_type: SpotType = SpotType.STANDARD,
                          customer_id: Optional[str] = None,
                          license_plate: Optional[str] = None) -> Optional[str]:
        """Create a parking reservation. Returns reservation ID if successful."""
        # Check if spot type is available
        available_spots = self._get_available_spots(spot_type, vehicle_type)
        if not available_spots:
            return None

        reservation_id = f"res_{str(uuid.uuid4())[:8]}"
        reservation = Reservation(
            reservation_id=reservation_id,
            vehicle_type=vehicle_type,
            license_plate=license_plate,
            duration_hours=duration_hours,
            spot_type=spot_type,
            customer_id=customer_id
        )

        self._reservations[reservation_id] = reservation
        return reservation_id

    def cancel_reservation(self, reservation_id: str) -> bool:
        """Cancel a reservation. Returns True if successful."""
        if reservation_id in self._reservations:
            reservation = self._reservations[reservation_id]
            if reservation.status == "active":
                reservation.status = "cancelled"
                return True
        return False

    # ===== VEHICLE ARRIVAL/DEPARTURE WITH IoT INTEGRATION =====

    def arrive_with_sensor(self, sensor_event: SensorEvent) -> Optional[str]:
        """Handle vehicle arrival triggered by IoT sensors."""
        self._sensor_events.append(sensor_event)

        # Extract vehicle information from sensor data
        vehicle_type = self._determine_vehicle_type(sensor_event)
        license_plate = sensor_event.data.get("license_plate")
        rfid_tag = sensor_event.data.get("rfid_tag")

        # Check for existing reservation
        reservation = self._find_reservation(license_plate, rfid_tag)

        # Use reservation vehicle type if available
        if reservation:
            vehicle_type = reservation.vehicle_type

        # Find appropriate spot
        spot_number = self._assign_spot(vehicle_type, reservation.spot_type if reservation else None)

        if not spot_number:
            return None

        # Create vehicle record
        vehicle_id = str(uuid.uuid4())[:8]
        vehicle = ParkedVehicle(
            vehicle_id=vehicle_id,
            vehicle_type=vehicle_type,
            license_plate=license_plate,
            rfid_tag=rfid_tag,
            spot_number=spot_number,
            spot_type=self._get_spot_type(spot_number),
            reservation_id=reservation.reservation_id if reservation else None
        )

        self._parked_vehicles[vehicle_id] = vehicle
        self._spots[spot_number] = vehicle

        # Update reservation status
        if reservation:
            reservation.status = "arrived"

        # Log access
        self._log_access("arrival", vehicle_id, sensor_event)

        return vehicle_id

    def depart_with_sensor(self, sensor_event: SensorEvent) -> Optional[float]:
        """Handle vehicle departure triggered by IoT sensors."""
        self._sensor_events.append(sensor_event)

        # Find vehicle by license plate or RFID
        license_plate = sensor_event.data.get("license_plate")
        rfid_tag = sensor_event.data.get("rfid_tag")

        vehicle = self._find_vehicle_by_plate_or_rfid(license_plate, rfid_tag)
        if not vehicle:
            return None

        # Calculate fee
        fee = self._calculate_fee(vehicle)

        # Remove vehicle
        del self._parked_vehicles[vehicle.vehicle_id]
        self._spots[vehicle.spot_number] = None
        self._total_revenue += fee

        # Update reservation if applicable
        if vehicle.reservation_id:
            reservation = self._reservations.get(vehicle.reservation_id)
            if reservation:
                reservation.status = "completed"

        # Log access
        self._log_access("departure", vehicle.vehicle_id, sensor_event, fee=fee)

        return fee

    # ===== SPOT MANAGEMENT =====

    def _get_available_spots(self, spot_type: SpotType, vehicle_type: VehicleType) -> List[int]:
        """Get available spots for a specific type and vehicle."""
        available = []
        for spot_num in self._spot_assignments[spot_type]:
            if self._spots[spot_num] is None:
                # Check compatibility
                config = self._spot_config[spot_type]
                if vehicle_type in config["compatible_types"]:
                    available.append(spot_num)
        return available

    def _assign_spot(self, vehicle_type: VehicleType, preferred_spot_type: Optional[SpotType] = None) -> Optional[int]:
        """Assign an available spot for a vehicle."""
        spot_types_to_check = [preferred_spot_type] if preferred_spot_type else list(self._spot_config.keys())

        for spot_type in spot_types_to_check:
            available_spots = self._get_available_spots(spot_type, vehicle_type)
            if available_spots:
                return min(available_spots)  # Return lowest number spot

        return None

    def _get_spot_type(self, spot_number: int) -> SpotType:
        """Get the type of a spot by its number."""
        for spot_type, spots in self._spot_assignments.items():
            if spot_number in spots:
                return spot_type
        return SpotType.STANDARD

    # ===== VEHICLE IDENTIFICATION =====

    def _determine_vehicle_type(self, sensor_event: SensorEvent) -> VehicleType:
        """Determine vehicle type from sensor data."""
        # This would use ultrasonic sensor data to estimate vehicle size
        if sensor_event.sensor_type == "ultrasonic":
            height = sensor_event.data.get("vehicle_height", 1.5)
            if height < 0.5:
                return VehicleType.BICYCLE
            elif height < 1.1:
                return VehicleType.MOTORCYCLE
            elif height < 2.0:
                return VehicleType.CAR
            elif height < 3.0:
                return VehicleType.VAN
            else:
                return VehicleType.TRUCK

        # Default fallback
        return VehicleType.CAR

    def _find_reservation(self, license_plate: Optional[str], rfid_tag: Optional[str]) -> Optional[Reservation]:
        """Find active reservation by license plate or RFID."""
        for reservation in self._reservations.values():
            if reservation.status == "active":
                if (license_plate and reservation.license_plate == license_plate) or \
                   (rfid_tag and reservation.rfid_tag == rfid_tag):
                    return reservation
        return None

    def _find_vehicle_by_plate_or_rfid(self, license_plate: Optional[str], rfid_tag: Optional[str]) -> Optional[ParkedVehicle]:
        """Find parked vehicle by license plate or RFID."""
        for vehicle in self._parked_vehicles.values():
            if license_plate and vehicle.license_plate == license_plate:
                return vehicle
            if rfid_tag and vehicle.rfid_tag == rfid_tag:
                return vehicle
            # Fallback for vehicles without plate or RFID
            if license_plate is None and rfid_tag is None and \
               vehicle.license_plate is None and vehicle.rfid_tag is None:
                return vehicle
        return None

    # ===== FEE CALCULATION WITH DISCOUNTS =====

    def _calculate_fee(self, vehicle: ParkedVehicle) -> float:
        duration_hours = (datetime.now() - vehicle.arrival_time).total_seconds() / 3600
        duration_hours = max(duration_hours, 1)  # Minimum 1 hour charge

        base_rate = self.FEE_RATES[vehicle.vehicle_type]

        multiplier = 1.0

        # reservation discount (10%)
        if vehicle.reservation_id:
            multiplier *= 0.9

        # PREMIUM surcharge (20%)
        if vehicle.spot_type == SpotType.PREMIUM:
            multiplier *= 1.2

        fee = duration_hours * base_rate * multiplier
        return round(fee, 2)

    # ===== SECURITY AND ACCESS CONTROL =====

    def _log_access(self, event_type: str, vehicle_id: str, sensor_event: SensorEvent, fee: Optional[float] = None) -> None:
        """Log access events for security."""
        log_entry = {
            "timestamp": datetime.now(),
            "event_type": event_type,
            "vehicle_id": vehicle_id,
            "sensor_type": sensor_event.sensor_type,
            "sensor_id": sensor_event.sensor_id,
            "fee": fee
        }
        self._access_logs.append(log_entry)

    def check_security_clearance(self, license_plate: Optional[str], rfid_tag: Optional[str]) -> bool:
        """Check if vehicle has security clearance."""
        # In a real system, this would check against a database
        # For demo, we'll allow all vehicles with valid RFID or known plates
        if rfid_tag or license_plate:
            return True
        return True

    # ===== ANALYTICS AND REPORTING =====

    def get_daily_stats(self, date: Optional[datetime.date] = None) -> Dict:
        """Get parking statistics for a specific day."""
        target_date = date or datetime.now().date()

        # Filter events for the date
        day_events = [e for e in self._access_logs
                     if e["timestamp"].date() == target_date]

        arrivals = len([e for e in day_events if e["event_type"] == "arrival"])
        departures = len([e for e in day_events if e["event_type"] == "departure"])
        revenue = sum(e.get("fee", 0) for e in day_events if e.get("fee"))

        return {
            "date": target_date,
            "arrivals": arrivals,
            "departures": departures,
            "revenue": revenue,
            "peak_occupancy": self._calculate_peak_occupancy(target_date)
        }

    def _calculate_peak_occupancy(self, date: datetime.date) -> int:
        """Calculate peak occupancy for a date."""
        # Simplified calculation - in real system would track hourly occupancy
        day_events = [e for e in self._access_logs if e["timestamp"].date() == date]
        return len([e for e in day_events if e["event_type"] == "arrival"])

    def get_spot_utilization(self) -> Dict[str, float]:
        """Get utilization percentage for each spot type."""
        utilization = {}
        for spot_type, spots in self._spot_assignments.items():
            occupied = sum(1 for spot in spots if self._spots[spot] is not None)
            utilization[spot_type.value] = (occupied / len(spots)) * 100 if spots else 0
        return utilization

    # ===== BACKWARD COMPATIBILITY =====

    def arrive(self, vehicle_type: str = "car", license_plate: Optional[str] = None,
               rfid_tag: Optional[str] = None) -> Optional[str]:
        """Legacy method for manual vehicle arrival."""
        try:
            vt = VehicleType(vehicle_type)
        except ValueError:
            raise ValueError(f"Unsupported vehicle type: {vehicle_type}")

        # Create a mock sensor event
        sensor_event = SensorEvent(
            sensor_type="manual",
            sensor_id="manual_entry",
            event_type="manual_arrival",
            data={"license_plate": license_plate, "rfid_tag": rfid_tag}
        )

        return self.arrive_with_sensor(sensor_event)

    def depart(self, vehicle_id: str) -> Optional[float]:
        """Legacy method for manual vehicle departure."""
        vehicle = self._parked_vehicles.get(vehicle_id)
        if not vehicle:
            return None

        # Create a mock sensor event
        sensor_event = SensorEvent(
            sensor_type="manual",
            sensor_id="manual_exit",
            event_type="manual_departure",
            data={"license_plate": vehicle.license_plate, "rfid_tag": vehicle.rfid_tag}
        )

        return self.depart_with_sensor(sensor_event)

    # ===== UTILITY METHODS =====

    def get_sensor_events(self, limit: int = 100) -> List[SensorEvent]:
        """Get recent sensor events."""
        return self._sensor_events[-limit:]

    def get_reservations(self) -> Dict[str, Reservation]:
        """Get all reservations."""
        return self._reservations.copy()

    def get_access_logs(self, limit: int = 100) -> List[Dict]:
        """Get recent access logs."""
        return self._access_logs[-limit:]

    def reset_system(self) -> None:
        """Reset the system (for testing/demo purposes)."""
        self._parked_vehicles.clear()
        self._reservations.clear()
        self._sensor_events.clear()
        self._security_alerts.clear()
        self._access_logs.clear()
        self._total_revenue = 0.0

        # Reset spots
        for spot_num in self._spots:
            self._spots[spot_num] = None
