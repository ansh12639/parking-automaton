#!/usr/bin/env python3
"""
Advanced Interactive Demo for IoT-Enabled Parking Automation System
"""

import sys
import os
from datetime import datetime
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.parking_automaton import IoTParkingAutomaton as ParkingAutomaton, SensorEvent, VehicleType, SpotType


def print_menu():
    print("\n" + "="*60)
    print("🚗 ADVANCED IoT PARKING AUTOMATION SYSTEM")
    print("="*60)
    print("1. Park a vehicle (manual)")
    print("2. Depart a vehicle (manual)")
    print("3. List parked vehicles")
    print("4. Get vehicle info")
    print("5. View current status & analytics")
    print("6. Create reservation")
    print("7. View reservations")
    print("8. Simulate IoT sensor events")
    print("9. Security & access control")
    print("10. System reset")
    print("0. Exit")
    print("="*60)


def main():
    # Initialize with expanded capacity (108 spots total)
    lot = ParkingAutomaton("iot_demo_lot")

    print("🤖 IoT Parking System Initialized!")
    print(f"Total Capacity: {lot.capacity} spots")
    print("- 50 Standard spots")
    print("- 10 Electric vehicle spots")
    print("- 15 Large vehicle spots")
    print("- 20 Motorcycle spots")
    print("- 5 Handicap spots")
    print("- 8 Premium spots")

    while True:
        print_menu()
        try:
            choice = input("Enter choice (0-10): ").strip()

            if choice == "1":
                # Park vehicle manually
                print("\n🚗 Manual Vehicle Parking")
                vehicle_types = ["car", "truck", "motorcycle", "electric_car", "electric_truck",
                               "bus", "van", "bicycle"]
                print("Available types:", ", ".join(vehicle_types))
                vehicle_type = input("Vehicle type: ").strip().lower()
                if vehicle_type not in vehicle_types:
                    print("❌ Invalid vehicle type")
                    continue

                license_plate = input("License plate (optional): ").strip() or None
                rfid_tag = input("RFID tag (optional): ").strip() or None

                vehicle_id = lot.arrive(vehicle_type, license_plate, rfid_tag)
                if vehicle_id:
                    print(f"✅ Vehicle parked! ID: {vehicle_id}")
                else:
                    print("❌ Parking lot is full")

            elif choice == "2":
                # Depart vehicle manually
                print("\n🚶 Manual Vehicle Departure")
                vehicle_id = input("Vehicle ID: ").strip()
                fee = lot.depart(vehicle_id)
                if fee is not None:
                    print(f"✅ Vehicle departed! Fee: ${fee:.2f}")
                else:
                    print("❌ Vehicle not found")

            elif choice == "3":
                # List vehicles
                print("\n📋 Currently Parked Vehicles:")
                vehicles = lot.list_parked_vehicles()
                if vehicles:
                    for v in vehicles:
                        print(f"  🆔 ID: {v.vehicle_id}")
                        print(f"  🚗 Type: {v.vehicle_type.value}")
                        print(f"  🅿️  Spot: {v.spot_number} ({v.spot_type.value})")
                        print(f"  🕒 Arrived: {v.arrival_time.strftime('%Y-%m-%d %H:%M:%S')}")
                        if v.license_plate:
                            print(f"  🔢 Plate: {v.license_plate}")
                        if v.rfid_tag:
                            print(f"  📻 RFID: {v.rfid_tag}")
                        if v.reservation_id:
                            print(f"  📅 Reservation: {v.reservation_id}")
                        print()
                else:
                    print("  No vehicles parked")

            elif choice == "4":
                # Get vehicle info
                print("\n🔍 Vehicle Information")
                vehicle_id = input("Vehicle ID: ").strip()
                vehicle = lot.get_vehicle_info(vehicle_id)
                if vehicle:
                    print(f"🆔 ID: {vehicle.vehicle_id}")
                    print(f"🚗 Type: {vehicle.vehicle_type.value}")
                    print(f"🅿️  Spot: {vehicle.spot_number} ({vehicle.spot_type.value})")
                    print(f"🕒 Arrived: {vehicle.arrival_time.strftime('%Y-%m-%d %H:%M:%S')}")
                    duration = (datetime.now() - vehicle.arrival_time).total_seconds() / 3600
                    print(f"⏱️  Duration: {duration:.2f} hours")
                    if vehicle.license_plate:
                        print(f"🔢 License Plate: {vehicle.license_plate}")
                    if vehicle.rfid_tag:
                        print(f"📻 RFID Tag: {vehicle.rfid_tag}")
                    if vehicle.reservation_id:
                        print(f"📅 Reservation: {vehicle.reservation_id}")
                    print(f"🔒 Security Clearance: {'✅' if vehicle.security_clearance else '❌'}")
                else:
                    print("❌ Vehicle not found")

            elif choice == "5":
                # Current status and analytics
                print("\n📊 System Status & Analytics")
                print(f"🏢 Lot ID: {lot.lot_id}")
                print(f"📏 Capacity: {lot.capacity}")
                print(f"🚗 Occupied: {lot.occupied}")
                print(f"🆓 Available: {lot.spots_remaining}")
                print(f"📊 State: {lot.state.upper()}")
                print(f"💰 Total Revenue: ${lot.total_revenue:.2f}")

                # Spot utilization
                utilization = lot.get_spot_utilization()
                print("\n📈 Spot Utilization:")
                for spot_type, percent in utilization.items():
                    print(f"  {spot_type.title()}: {percent:.1f}%")

                # Daily stats
                stats = lot.get_daily_stats()
                print(f"\n📅 Today's Statistics:")
                print(f"  Arrivals: {stats['arrivals']}")
                print(f"  Departures: {stats['departures']}")
                print(f"  Revenue: ${stats['revenue']:.2f}")
                print(f"  Peak Occupancy: {stats['peak_occupancy']}")

            elif choice == "6":
                # Create reservation
                print("\n📅 Create Parking Reservation")
                vehicle_types = ["car", "truck", "motorcycle", "electric_car", "electric_truck",
                               "bus", "van", "bicycle"]
                print("Available vehicle types:", ", ".join(vehicle_types))
                vehicle_type = input("Vehicle type: ").strip().lower()
                if vehicle_type not in vehicle_types:
                    print("❌ Invalid vehicle type")
                    continue

                duration = int(input("Duration (hours): ").strip() or "1")
                spot_types = ["standard", "electric", "large", "motorcycle", "handicap", "premium"]
                print("Available spot types:", ", ".join(spot_types))
                spot_type = input("Preferred spot type: ").strip().lower() or "standard"
                if spot_type not in spot_types:
                    print("❌ Invalid spot type")
                    continue

                customer_id = input("Customer ID (optional): ").strip() or None
                license_plate = input("License plate (optional): ").strip() or None

                vt = VehicleType(vehicle_type)
                st = SpotType(spot_type)

                reservation_id = lot.create_reservation(vt, duration, st, customer_id, license_plate)
                if reservation_id:
                    print(f"✅ Reservation created! ID: {reservation_id}")
                    print("💡 Tip: Vehicles with reservations get 10% discount!")
                else:
                    print("❌ Could not create reservation (no spots available)")

            elif choice == "7":
                # View reservations
                print("\n📋 Current Reservations:")
                reservations = lot.get_reservations()
                if reservations:
                    for res in reservations.values():
                        print(f"  🆔 ID: {res.reservation_id}")
                        print(f"  🚗 Type: {res.vehicle_type.value}")
                        print(f"  ⏱️  Duration: {res.duration_hours} hours")
                        print(f"  🅿️  Spot Type: {res.spot_type.value}")
                        print(f"  📊 Status: {res.status}")
                        if res.customer_id:
                            print(f"  👤 Customer: {res.customer_id}")
                        if res.license_plate:
                            print(f"  🔢 Plate: {res.license_plate}")
                        print()
                else:
                    print("  No reservations found")

            elif choice == "8":
                # Simulate IoT sensor events
                print("\n🤖 IoT Sensor Simulation")
                print("1. Ultrasonic car detection (entry)")
                print("2. RFID tag read (entry)")
                print("3. ANPR license plate recognition (entry)")
                print("4. Gate sensor (exit)")
                print("5. Multiple vehicle arrival simulation")
                sensor_choice = input("Choose sensor event (1-5): ").strip()

                if sensor_choice == "1":
                    # Ultrasonic detection
                    height = float(input("Vehicle height in meters (1.2=car, 3.0=truck): ").strip() or "1.5")
                    event = SensorEvent(
                        sensor_type="ultrasonic",
                        sensor_id="entry_sensor_1",
                        event_type="vehicle_detected",
                        data={"vehicle_height": height}
                    )
                    vehicle_id = lot.arrive_with_sensor(event)
                    if vehicle_id:
                        print(f"✅ Ultrasonic sensor triggered! Vehicle arrived, ID: {vehicle_id}")
                    else:
                        print("❌ Could not park vehicle")

                elif sensor_choice == "2":
                    # RFID
                    rfid_tag = input("RFID tag ID: ").strip() or f"rfid_{str(uuid.uuid4())[:8]}"
                    event = SensorEvent(
                        sensor_type="rfid",
                        sensor_id="rfid_reader_entry",
                        event_type="rfid_read",
                        data={"rfid_tag": rfid_tag}
                    )
                    vehicle_id = lot.arrive_with_sensor(event)
                    if vehicle_id:
                        print(f"✅ RFID sensor triggered! Vehicle arrived, ID: {vehicle_id}")
                    else:
                        print("❌ Could not park vehicle")

                elif sensor_choice == "3":
                    # ANPR
                    license_plate = input("License plate: ").strip() or f"ABC{str(uuid.uuid4())[:4].upper()}"
                    event = SensorEvent(
                        sensor_type="anpr",
                        sensor_id="entry_camera_1",
                        event_type="plate_recognized",
                        data={"license_plate": license_plate}
                    )
                    vehicle_id = lot.arrive_with_sensor(event)
                    if vehicle_id:
                        print(f"✅ ANPR camera triggered! Vehicle arrived, ID: {vehicle_id}")
                    else:
                        print("❌ Could not park vehicle")

                elif sensor_choice == "4":
                    # Gate opening (departure)
                    identifier = input("License plate or RFID tag: ").strip()
                    # Try to determine if it's a plate or RFID
                    if len(identifier) > 10:  # Likely RFID
                        data = {"rfid_tag": identifier}
                    else:
                        data = {"license_plate": identifier}

                    event = SensorEvent(
                        sensor_type="gate",
                        sensor_id="exit_gate_1",
                        event_type="gate_opened",
                        data=data
                    )
                    fee = lot.depart_with_sensor(event)
                    if fee is not None:
                        print(f"✅ Gate sensor triggered! Vehicle departed, Fee: ${fee:.2f}")
                    else:
                        print("❌ Vehicle not found")

                elif sensor_choice == "5":
                    # Multiple vehicle simulation
                    print("🚗 Simulating busy period with multiple arrivals...")
                    vehicles = [
                        ("ultrasonic", {"vehicle_height": 1.5}),  # Car
                        ("rfid", {"rfid_tag": f"rfid_{uuid.uuid4().hex[:8]}"}),
                        ("anpr", {"license_plate": f"XYZ{uuid.uuid4().hex[:4].upper()}"}),
                        ("ultrasonic", {"vehicle_height": 0.8}),  # Motorcycle
                        ("ultrasonic", {"vehicle_height": 3.2}),  # Truck
                    ]

                    for sensor_type, data in vehicles:
                        event = SensorEvent(
                            sensor_type=sensor_type,
                            sensor_id=f"{sensor_type}_sensor_1",
                            event_type="vehicle_detected" if sensor_type == "ultrasonic" else
                                       "rfid_read" if sensor_type == "rfid" else "plate_recognized",
                            data=data
                        )
                        vehicle_id = lot.arrive_with_sensor(event)
                        if vehicle_id:
                            print(f"  ✅ {sensor_type.upper()} → Vehicle {vehicle_id} arrived")
                        else:
                            print(f"  ❌ {sensor_type.upper()} → Parking full")

                else:
                    print("❌ Invalid choice")

            elif choice == "9":
                # Security and access control
                print("\n🔒 Security & Access Control")
                print("1. Check security clearance")
                print("2. View access logs")
                print("3. View sensor events")
                security_choice = input("Choose option (1-3): ").strip()

                if security_choice == "1":
                    license_plate = input("License plate: ").strip() or None
                    rfid_tag = input("RFID tag: ").strip() or None
                    clearance = lot.check_security_clearance(license_plate, rfid_tag)
                    print(f"🔒 Security Clearance: {'✅ GRANTED' if clearance else '❌ DENIED'}")

                elif security_choice == "2":
                    logs = lot.get_access_logs(10)
                    print("📋 Recent Access Logs:")
                    for log in logs[-5:]:  # Show last 5
                        print(f"  {log['timestamp'].strftime('%H:%M:%S')} - {log['event_type'].upper()} - {log['vehicle_id']} ({log['sensor_type']})")

                elif security_choice == "3":
                    events = lot.get_sensor_events(10)
                    print("🤖 Recent Sensor Events:")
                    for event in events[-5:]:  # Show last 5
                        print(f"  {event.timestamp.strftime('%H:%M:%S')} - {event.sensor_type.upper()} - {event.event_type}")

                else:
                    print("❌ Invalid choice")

            elif choice == "10":
                # System reset
                confirm = input("⚠️  Reset entire system? This will clear all data (y/N): ").strip().lower()
                if confirm == "y":
                    lot.reset_system()
                    print("🔄 System reset complete!")
                else:
                    print("Reset cancelled")

            elif choice == "0":
                print("\n👋 Thank you for using the IoT Parking System!")
                break

            else:
                print("❌ Invalid choice - please select 0-10")

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
