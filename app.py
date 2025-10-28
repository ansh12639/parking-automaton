from src.parking_automaton import ParkingAutomaton


def main() -> None:
    lot = ParkingAutomaton(capacity=5)
    print(f"Initial: state={lot.state} ({lot.occupied}/{lot.capacity})")

    # Fill up
    while lot.arrive():
        print(f"Arrive -> state={lot.state} ({lot.occupied}/{lot.capacity}), spots={lot.spots_remaining}")

    print(f"Extra arrive accepted? {lot.arrive()} (should be False)")

    # Empty out
    while lot.depart():
        print(f"Depart -> state={lot.state} ({lot.occupied}/{lot.capacity}), spots={lot.spots_remaining}")

    print(f"Extra depart accepted? {lot.depart()} (should be False)")


if __name__ == "__main__":
    main()
