from __future__ import annotations

from dataclasses import dataclass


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
        self._capacity = int(capacity)
        self._occupied = 0

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def occupied(self) -> int:
        return self._occupied

    @property
    def spots_remaining(self) -> int:
        return self._capacity - self._occupied

    @property
    def state(self) -> str:
        if self._occupied == 0:
            return "empty"
        if self._occupied >= self._capacity:
            return "full"
        return "available"

    def arrive(self, n: int = 1) -> bool:
        """Attempt to park n cars. Returns True if accepted, False if rejected."""
        n = int(n)
        if n <= 0:
            raise ValueError("n must be positive")
        if self._occupied + n > self._capacity:
            return False
        self._occupied += n
        return True

    def depart(self, n: int = 1) -> bool:
        """Attempt to depart n cars. Returns True if accepted, False if rejected."""
        n = int(n)
        if n <= 0:
            raise ValueError("n must be positive")
        if self._occupied - n < 0:
            return False
        self._occupied -= n
        return True
