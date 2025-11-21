# Parking Automaton

A simple Python project implementing a finite-state automaton that models a parking lot with a fixed capacity. This is an educational example demonstrating state management, object-oriented programming, and basic validation in Python.

## Features
- **State Tracking**: Automatically determines the parking lot's state based on occupancy:
  - "empty": No cars parked.
  - "available": Some spots are free.
  - "full": All spots are occupied.
- **Car Management**: Simulate arrivals (parking) and departures (leaving) with validation to prevent invalid operations.
- **Properties**: Access current state, occupied spots, capacity, and remaining spots.
- **Error Handling**: Raises errors for invalid inputs (e.g., negative capacity).

## Quickstart
1. **Install Dependencies**: `pip install -r requirements.txt`
2. **Run Demo**: `python app.py` (see a sample simulation in the console).
3. **Run Tests**: `pytest -q` (verify all functionality with unit tests).

## Usage Example
```python
from src.parking_automaton import ParkingAutomaton

# Create a parking lot with 3 spots
lot = ParkingAutomaton(3)

# Check initial state
print(lot.state)  # "empty"
print(lot.occupied)  # 0

# Park 2 cars
lot.arrive(2)
print(lot.state)  # "available"

# Try to park 2 more (only 1 spot left)
success = lot.arrive(2)
print(success)  # False (rejected)
```

## Project Structure
- `src/parking_automaton/automaton.py`: Core `ParkingAutomaton` class.
- `src/parking_automaton/__init__.py`: Package exports.
- `tests/test_automaton.py`: Unit tests.
- `app.py`: Demo script.
- `requirements.txt`: Dependencies (pytest for testing).
