import sys
import elevator


def main() -> int:

    e1 = elevator.Elevator()
    print(e1.floor_num)
    return 0


if __name__ == "__main__":
    sys.exit(main())