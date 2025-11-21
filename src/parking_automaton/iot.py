from __future__ import annotations

from dataclasses import dataclass
from typing import List, Union, Optional
from enum import Enum
from .automaton_simple import ParkingAutomaton


class VehicleType(Enum):
    CAR = "car"
    TRUCK = "truck"
    MOTORCYCLE = "motorcycle"


class SpotType(Enum):
    REGULAR = "regular"
    HANDICAP = "handicap"
    ELECTRIC = "electric"


@dataclass
class SensorEvent:
    event_type: str
    vehicle_type: str
    license_plate: Optional[str] = None
    rfid_tag: Optional[str] = None

    def __post_init__(self):
        if self.event_type not in ["arrival", "departure"]:
            raise ValueError("Invalid event type")


class IoTManager:
    def __init__(self):
        self.sensors: List[ParkingSensor] = []
        self.readers: List[Union[RFIDReader, LicensePlateReader]] = []
        self.automaton: Optional[ParkingAutomaton] = None

    def add_sensor(self, sensor: ParkingSensor):
        self.sensors.append(sensor)
        sensor.manager = self

    def add_reader(self, reader: Union[RFIDReader, LicensePlateReader]):
        self.readers.append(reader)
        reader.manager = self

    def connect_automaton(self, automaton: ParkingAutomaton):
        self.automaton = automaton


class RFIDReader:
    def __init__(self, reader_id: str):
        self.reader_id = reader_id
        self.manager: Optional[IoTManager] = None

    def detect(self, event: SensorEvent):
        if self.manager and self.manager.automaton:
            if event.event_type == "arrival":
                vehicle_id = self.manager.automaton.arrive(event.vehicle_type)
                if vehicle_id:
                    vehicle = self.manager.automaton.get_vehicle_info(vehicle_id)
                    if vehicle:
                        vehicle.rfid_tag = event.rfid_tag
            elif event.event_type == "departure":
                self.manager.automaton.depart_by_tag(rfid_tag=event.rfid_tag)


class LicensePlateReader:
    def __init__(self, reader_id: str):
        self.reader_id = reader_id
        self.manager: Optional[IoTManager] = None

    def detect(self, event: SensorEvent):
        if self.manager and self.manager.automaton:
            if event.event_type == "arrival":
                vehicle_id = self.manager.automaton.arrive(event.vehicle_type)
                if vehicle_id:
                    vehicle = self.manager.automaton.get_vehicle_info(vehicle_id)
                    if vehicle:
                        vehicle.license_plate = event.license_plate
            elif event.event_type == "departure":
                self.manager.automaton.depart_by_tag(license_plate=event.license_plate)


class ParkingSensor:
    def __init__(self, sensor_id: str, spot_number: int):
        self.sensor_id = sensor_id
        self.spot_number = spot_number
        self.manager: Optional[IoTManager] = None

    def detect(self, event: SensorEvent):
        if self.manager and self.manager.automaton:
            if event.event_type == "arrival":
                vehicle_id = self.manager.automaton.arrive(event.vehicle_type)
                if vehicle_id:
                    vehicle = self.manager.automaton.get_vehicle_info(vehicle_id)
                    if vehicle:
                        vehicle.spot_number = self.spot_number
            elif event.event_type == "departure":
                self.manager.automaton.depart_by_spot(self.spot_number)
