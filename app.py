from src.parking_automaton import ParkingAutomaton, ParkedVehicle
import time
import datetime


def main() -> None:
    # Create a parking lot with 5 spots
    lot = ParkingAutomaton(capacity=5)
    print("=== Advanced Parking Automaton Demo ===")
    print(f"Lot capacity: {lot.capacity} spots")
    print(f"Fee rates: {lot._fee_rates}")
    print(f"Initial state: {lot.state} ({lot.occupied}/{lot.capacity})")
    print()

    # Park some vehicles
    print("=== Parking Vehicles ===")
    vehicle_ids = []
    vehicle_types = ["car", "truck", "motorcycle", "car", "truck"]

    for i, v_type in enumerate(vehicle_types):
        vehicle_id = lot.arrive(v_type)
        if vehicle_id:
            vehicle_ids.append(vehicle_id)
            vehicle = lot.get_vehicle_info(vehicle_id)
            print(f"Parked {v_type} (ID: {vehicle_id}) at spot {vehicle.spot_number}")
            print(f"  State: {lot.state} ({lot.occupied}/{lot.capacity})")
        else:
            print(f"Failed to park {v_type} - lot is full")
        print()

    # List all parked vehicles
    print("=== Currently Parked Vehicles ===")
    for vehicle in lot.list_parked_vehicles():
        print(f"ID: {vehicle.vehicle_id}, Type: {vehicle.vehicle_type}, Spot: {vehicle.spot_number}, Arrived: {vehicle.arrival_time.strftime('%H:%M:%S')}")
    print()

    # Simulate time passage (in real app, this would be automatic)
    print("=== Simulating Time Passage (2 hours) ===")
    time.sleep(1)  # Just for demo
    print("Time has passed...")
    print()

    # Depart vehicles and calculate fees
    print("=== Departing Vehicles ===")
    for vehicle_id in vehicle_ids:
        vehicle = lot.get_vehicle_info(vehicle_id)
        if vehicle:
            # Manually set arrival time to simulate 2 hours ago for demo
            vehicle.arrival_time = datetime.datetime.now() - datetime.timedelta(hours=2)

            fee = lot.depart(vehicle_id)
            print(f"Departed {vehicle.vehicle_type} (ID: {vehicle_id}) - Fee: ${fee:.2f}")
            print(f"  State: {lot.state} ({lot.occupied}/{lot.capacity})")
        print()

    print(f"Total revenue: ${lot.total_revenue:.2f}")
    print("Demo complete!")


if __name__ == "__main__":
    main()
