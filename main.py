import elevator

def main():
    first_elevator = elevator.Elevator(floors=10, start_floor=0)
    print("first_elevator DFA demo. Commands: request <floor>, arrive, open_door, close_door, emergency, maintenance, reset, status, quit")

    while True:
        try:
            cmd = input(f"[{first_elevator.state.value}] floor {first_elevator.current_floor} > ").strip()
        except EOFError:
            break

        if not cmd:
            continue

        parts = cmd.split()
        try:
            if parts[0] == "quit":
                break
            elif parts[0] == "status":
                print(first_elevator.status())
            elif parts[0] == "request":
                first_elevator.request_floor(int(parts[1]))
                print(first_elevator.status())
            elif parts[0] == "arrive":
                first_elevator.arrive()
                print(first_elevator.status())
            elif parts[0] == "open_door":
                first_elevator.open_door()
                print(first_elevator.status())
            elif parts[0] == "close_door":
                first_elevator.close_door()
                print(first_elevator.status())
            elif parts[0] == "emergency":
                first_elevator.emergency_trigger()
                print(first_elevator.status())
            elif parts[0] == "maintenance":
                first_elevator.maintenance()
                print(first_elevator.status())
            elif parts[0] == "reset":
                first_elevator.reset()
                print(first_elevator.status())
            else:
                print("Unknown command. Try: request, arrive, open_door, close_door, emergency, maintenance, reset, status, quit")
        except (elevator.InvalidInputError, elevator.InvalidTransitionError, IndexError, ValueError) as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()