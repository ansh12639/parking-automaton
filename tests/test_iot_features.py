#!/usr/bin/env python3
"""
Comprehensive tests for IoT-enabled parking automation features
"""

import pytest
from datetime import datetime, timedelta
from src.parking_automaton import (
    IoTParkingAutomaton as ParkingAutomaton,
    SensorEvent,
    VehicleType,
    SpotType,
    ParkedVehicle,
    Reservation
)



class TestIoTFeatures:
    """Test IoT sensor integration and advanced features."""

    def setup_method(self):
        """Set up test fixtures."""
        self.lot = ParkingAutomaton("test_lot")

    def test_ultrasonic_vehicle_detection(self):
        """Test ultrasonic sensor vehicle type detection."""
        # Test car detection
        event = SensorEvent(
            sensor_type="ultrasonic",
            sensor_id="sensor_1",
            event_type="vehicle_detected",
            data={"vehicle_height": 1.5}
        )
        vehicle_id = self.lot.arrive_with_sensor(event)
        assert vehicle_id is not None
        vehicle = self.lot.get_vehicle_info(vehicle_id)
        assert vehicle.vehicle_type == VehicleType.CAR

        # Test motorcycle detection
        event2 = SensorEvent(
            sensor_type="ultrasonic",
            sensor_id="sensor_2",
            event_type="vehicle_detected",
            data={"vehicle_height": 0.8}
        )
        vehicle_id2 = self.lot.arrive_with_sensor(event2)
        vehicle2 = self.lot.get_vehicle_info(vehicle_id2)
        assert vehicle2.vehicle_type == VehicleType.MOTORCYCLE

        # Test truck detection
        event3 = SensorEvent(
            sensor_type="ultrasonic",
            sensor_id="sensor_3",
            event_type="vehicle_detected",
            data={"vehicle_height": 3.2}
        )
        vehicle_id3 = self.lot.arrive_with_sensor(event3)
        vehicle3 = self.lot.get_vehicle_info(vehicle_id3)
        assert vehicle3.vehicle_type == VehicleType.TRUCK

    def test_rfid_sensor_integration(self):
        """Test RFID-based vehicle entry."""
        rfid_tag = "rfid_test_123"

        event = SensorEvent(
            sensor_type="rfid",
            sensor_id="rfid_reader_1",
            event_type="rfid_read",
            data={"rfid_tag": rfid_tag}
        )

        vehicle_id = self.lot.arrive_with_sensor(event)
        assert vehicle_id is not None

        vehicle = self.lot.get_vehicle_info(vehicle_id)
        assert vehicle.rfid_tag == rfid_tag
        assert vehicle.security_clearance == True

    def test_anpr_sensor_integration(self):
        """Test license plate recognition entry."""
        license_plate = "TEST123"

        event = SensorEvent(
            sensor_type="anpr",
            sensor_id="camera_1",
            event_type="plate_recognized",
            data={"license_plate": license_plate}
        )

        vehicle_id = self.lot.arrive_with_sensor(event)
        assert vehicle_id is not None

        vehicle = self.lot.get_vehicle_info(vehicle_id)
        assert vehicle.license_plate == license_plate

    def test_gate_sensor_departure(self):
        """Test gate sensor triggered departure."""
        # First arrive via RFID
        arrive_event = SensorEvent(
            sensor_type="rfid",
            sensor_id="rfid_reader_1",
            event_type="rfid_read",
            data={"rfid_tag": "depart_test_rfid"}
        )
        vehicle_id = self.lot.arrive_with_sensor(arrive_event)
        assert vehicle_id is not None

        # Then depart via gate sensor
        depart_event = SensorEvent(
            sensor_type="gate",
            sensor_id="exit_gate_1",
            event_type="gate_opened",
            data={"rfid_tag": "depart_test_rfid"}
        )
        fee = self.lot.depart_with_sensor(depart_event)
        assert fee is not None
        assert fee >= 0.0

    def test_reservation_system(self):
        """Test reservation creation and management."""
        # Create reservation
        reservation_id = self.lot.create_reservation(
            vehicle_type=VehicleType.CAR,
            duration_hours=2,
            spot_type=SpotType.STANDARD,
            customer_id="customer_123",
            license_plate="RES123"
        )
        assert reservation_id is not None

        # Check reservation exists
        reservations = self.lot.get_reservations()
        assert reservation_id in reservations
        reservation = reservations[reservation_id]
        assert reservation.status == "active"
        assert reservation.vehicle_type == VehicleType.CAR
        assert reservation.spot_type == SpotType.STANDARD

        # Test reservation cancellation
        success = self.lot.cancel_reservation(reservation_id)
        assert success == True
        reservation = self.lot.get_reservations()[reservation_id]
        assert reservation.status == "cancelled"

    def test_spot_assignment_logic(self):
        """Test intelligent spot assignment."""
        # Test standard car gets standard spot
        event = SensorEvent(
            sensor_type="ultrasonic",
            sensor_id="sensor_1",
            event_type="vehicle_detected",
            data={"vehicle_height": 1.5}
        )
        vehicle_id = self.lot.arrive_with_sensor(event)
        vehicle = self.lot.get_vehicle_info(vehicle_id)
        assert vehicle.spot_type == SpotType.STANDARD

    def test_fee_calculation_with_discounts(self):
        """Test advanced fee calculation with discounts."""
        # Create reservation first
        reservation_id = self.lot.create_reservation(
            vehicle_type=VehicleType.ELECTRIC_CAR,
            duration_hours=1,
            spot_type=SpotType.PREMIUM,
            license_plate="EV123"
        )

        # Arrive with reservation
        event = SensorEvent(
            sensor_type="anpr",
            sensor_id="camera_1",
            event_type="plate_recognized",
            data={"license_plate": "EV123"}
        )
        vehicle_id = self.lot.arrive_with_sensor(event)
        assert vehicle_id is not None

        # Depart immediately to test fee
        depart_event = SensorEvent(
            sensor_type="gate",
            sensor_id="exit_gate_1",
            event_type="gate_opened",
            data={"license_plate": "EV123"}
        )
        fee = self.lot.depart_with_sensor(depart_event)

        # Electric car (2.5/hr) + reservation discount (10%) + premium surcharge (20%)
        expected_fee = 2.7  # For 1 hour
        assert abs(fee - expected_fee) < 0.01

    def test_security_clearance(self):
        """Test security and access control."""
        # Test valid RFID clearance
        clearance = self.lot.check_security_clearance(None, "valid_rfid")
        assert clearance == True

        # Test valid license plate clearance
        clearance = self.lot.check_security_clearance("VALID_PLATE", None)
        assert clearance == True

        # Test no credentials (should still pass for demo)
        clearance = self.lot.check_security_clearance(None, None)
        assert clearance == True

    def test_analytics_and_reporting(self):
        """Test analytics and reporting features."""
        # Add some activity
        event = SensorEvent(
            sensor_type="ultrasonic",
            sensor_id="sensor_1",
            event_type="vehicle_detected",
            data={"vehicle_height": 1.5}
        )
        vehicle_id = self.lot.arrive_with_sensor(event)

        # Get daily stats
        stats = self.lot.get_daily_stats()
        assert "arrivals" in stats
        assert "departures" in stats
        assert "revenue" in stats
        assert stats["arrivals"] >= 1

        # Get spot utilization
        utilization = self.lot.get_spot_utilization()
        assert SpotType.STANDARD.value in utilization
        assert SpotType.ELECTRIC.value in utilization

        # Clean up
        depart_event = SensorEvent(
            sensor_type="gate",
            sensor_id="exit_gate_1",
            event_type="gate_opened",
            data={"license_plate": self.lot.get_vehicle_info(vehicle_id).license_plate}
        )
        self.lot.depart_with_sensor(depart_event)

    def test_sensor_event_logging(self):
        """Test sensor event logging and retrieval."""
        # Trigger some sensor events
        event1 = SensorEvent(
            sensor_type="ultrasonic",
            sensor_id="sensor_1",
            event_type="vehicle_detected",
            data={"vehicle_height": 1.5}
        )
        self.lot.arrive_with_sensor(event1)

        event2 = SensorEvent(
            sensor_type="rfid",
            sensor_id="rfid_reader_1",
            event_type="rfid_read",
            data={"rfid_tag": "test_rfid"}
        )
        self.lot.arrive_with_sensor(event2)

        # Check sensor events are logged
        events = self.lot.get_sensor_events(10)
        assert len(events) >= 2

        # Check access logs
        logs = self.lot.get_access_logs(10)
        assert len(logs) >= 2

    def test_system_reset(self):
        """Test system reset functionality."""
        # Add some data
        event = SensorEvent(
            sensor_type="ultrasonic",
            sensor_id="sensor_1",
            event_type="vehicle_detected",
            data={"vehicle_height": 1.5}
        )
        self.lot.arrive_with_sensor(event)

        reservation_id = self.lot.create_reservation(VehicleType.CAR, 1, SpotType.STANDARD)

        # Verify data exists
        assert len(self.lot.get_reservations()) > 0
        assert self.lot.occupied > 0
        assert self.lot.total_revenue >= 0

        # Reset system
        self.lot.reset_system()

        # Verify reset
        assert len(self.lot.get_reservations()) == 0
        assert self.lot.occupied == 0
        assert self.lot.total_revenue == 0.0

    def test_backward_compatibility(self):
        """Test that legacy methods still work."""
        # Test legacy arrive method
        vehicle_id = self.lot.arrive("car", "LEGACY123", "legacy_rfid")
        assert vehicle_id is not None

        vehicle = self.lot.get_vehicle_info(vehicle_id)
        assert vehicle.vehicle_type == VehicleType.CAR
        assert vehicle.license_plate == "LEGACY123"
        assert vehicle.rfid_tag == "legacy_rfid"

        # Test legacy depart method
        fee = self.lot.depart(vehicle_id)
        assert fee is not None

    def test_multi_sensor_integration(self):
        """Test complex multi-sensor scenarios."""
        # Simulate busy period with multiple vehicles
        vehicles_data = [
            {"type": "ultrasonic", "data": {"vehicle_height": 1.5}},  # Car
            {"type": "rfid", "data": {"rfid_tag": "rfid_001"}},
            {"type": "anpr", "data": {"license_plate": "ABC001"}},
            {"type": "ultrasonic", "data": {"vehicle_height": 0.8}},  # Motorcycle
        ]

        vehicle_ids = []
        for i, vehicle_data in enumerate(vehicles_data):
            event = SensorEvent(
                sensor_type=vehicle_data["type"],
                sensor_id=f"sensor_{i}",
                event_type="vehicle_detected" if vehicle_data["type"] == "ultrasonic" else
                          "rfid_read" if vehicle_data["type"] == "rfid" else "plate_recognized",
                data=vehicle_data["data"]
            )
            vehicle_id = self.lot.arrive_with_sensor(event)
            assert vehicle_id is not None
            vehicle_ids.append(vehicle_id)

        # Verify all vehicles parked
        assert self.lot.occupied == len(vehicles_data)

        # Simulate departures
        for vehicle_id in vehicle_ids:
            vehicle = self.lot.get_vehicle_info(vehicle_id)
            depart_event = SensorEvent(
                sensor_type="gate",
                sensor_id="exit_gate_1",
                event_type="gate_opened",
                data={"license_plate": vehicle.license_plate, "rfid_tag": vehicle.rfid_tag}
            )
            fee = self.lot.depart_with_sensor(depart_event)
            assert fee is not None

        # Verify all departed
        assert self.lot.occupied == 0
        assert self.lot.total_revenue > 0
