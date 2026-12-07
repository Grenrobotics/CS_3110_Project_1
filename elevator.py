from enum import Enum


class ElevatorState(Enum):
    IDLE = "Idle"
    MOVING_UP = "Moving_Up"
    MOVING_DOWN = "Moving_Down"
    ARRIVED_AT_DESTINATION = "Arrived_at_Destination"
    DOOR_OPEN = "Door_Open"
    DOOR_CLOSED = "Door_Closed"
    OUT_OF_SERVICE = "Out_of_Service"
    EMERGENCY_STOP = "Emergency_Stop"


class InvalidInputError(ValueError):
    """Raised for invalid floors/inputs."""


class InvalidTransitionError(RuntimeError):
    """Raised when an input is not valid for the current DFA state."""


class Elevator:
    # 5-tuple DFA representation
    Q = {
        ElevatorState.IDLE,
        ElevatorState.MOVING_UP,
        ElevatorState.MOVING_DOWN,
        ElevatorState.ARRIVED_AT_DESTINATION,
        ElevatorState.DOOR_OPEN,
        ElevatorState.DOOR_CLOSED,
        ElevatorState.OUT_OF_SERVICE,
        ElevatorState.EMERGENCY_STOP,
    }

    SIGMA = {
        "floor_request",
        "arrive_at_floor",
        "open_door",
        "close_door",
        "emergency_trigger",
        "reset",
        "maintenance",
    }

    Q0 = ElevatorState.IDLE  # initial state

    F = {
        ElevatorState.IDLE,
        ElevatorState.OUT_OF_SERVICE,
    }

    def __init__(self, floors:int = None, start_floor: int = None):
        if floors is None:
            floors = list(range(10))

        try:
            floor_list = list(range(floors))
        except (TypeError, ValueError) as e:
            raise InvalidInputError(f"Invalid floors {floors!r}; expected integers.") from e

        if start_floor is None:
            start_floor = floor_list[0]

        try:
            start_floor = int(start_floor)
        except (TypeError, ValueError) as e:
            raise InvalidInputError(f"Invalid start_floor {start_floor!r}.") from e

        if start_floor not in floor_list:
            raise InvalidInputError(f"start_floor {start_floor} is not in floors {floor_list}.")

        self.floors = floor_list
        self.current_floor = start_floor
        self.state = ElevatorState.IDLE
        self.target_floor = None
        self.direction = None  # "up" or "down"
        self.requests = []     # pending floor requests

    def _validate_floor(self, floor):
        try:
            floor = int(floor)
        except (TypeError, ValueError) as e:
            raise InvalidInputError(f"Invalid floor {floor!r}; expected an integer.") from e

        if floor not in self.floors:
            raise InvalidInputError(
                f"Floor {floor} is outside the configured range "
                f"({min(self.floors)}-{max(self.floors)})."
            )
        return floor

    def _set_state(self, new_state):
        if new_state not in self.Q:
            raise InvalidTransitionError(f"Unknown state {new_state!r}.")
        self.state = new_state
        return self.state

    def request_floor(self, floor):
        """Handle the `floor_request` input."""
        target = self._validate_floor(floor)

        if self.state in {ElevatorState.EMERGENCY_STOP, ElevatorState.OUT_OF_SERVICE}:
            raise InvalidTransitionError(f"Cannot process floor_request while {self.state.value}.")

        if target == self.current_floor:
            raise InvalidInputError("Target floor is the current floor; use open_door/close_door flow instead.")

        if target == self.target_floor:
            return self.state  # already heading there

        if target not in self.requests:
            self.requests.append(target)

        # Don't start moving until the doors close for the first time 
        if self.state == ElevatorState.DOOR_CLOSED:
            self.target_floor = self.requests.pop(0) if self.requests else None
            if self.target_floor is not None:
                self.direction = "up" if self.target_floor > self.current_floor else "down"
                return self._set_state(
                    ElevatorState.MOVING_UP if self.direction == "up" else ElevatorState.MOVING_DOWN
                )

        # Already moving/arrived: request is queued; DFA state does not change.
        return self.state

    def arrive(self):
        """Handle the `arrive_at_floor` input."""
        if self.state not in {ElevatorState.MOVING_UP, ElevatorState.MOVING_DOWN}:
            raise InvalidTransitionError(f"arrive_at_floor is only valid from Moving_Up/Moving_Down, not {self.state.value}.")

        if self.target_floor is None:
            raise InvalidTransitionError("No target floor set; cannot arrive.")

        self.current_floor = self.target_floor
        self.target_floor = None
        return self._set_state(ElevatorState.ARRIVED_AT_DESTINATION)

    def open_door(self):
        """Handle the `open_door` input."""
        if self.state not in  {ElevatorState.ARRIVED_AT_DESTINATION, ElevatorState.IDLE}:
            raise InvalidTransitionError(f"open_door is only valid from Arrived_at_Destination, not {self.state.value}.")
        return self._set_state(ElevatorState.DOOR_OPEN)

    def close_door(self):
        """Handle the `close_door` input."""
        if self.state != ElevatorState.DOOR_OPEN:
            raise InvalidTransitionError(f"close_door is only valid from Door_Open, not {self.state.value}.")

        self.state = ElevatorState.DOOR_CLOSED

        # Automatically start the next queued request after doors close.
        if self.requests:
            self.target_floor = self.requests.pop(0)
            self.direction = "up" if self.target_floor > self.current_floor else "down"
            return self._set_state(
                ElevatorState.MOVING_UP if self.direction == "up" else ElevatorState.MOVING_DOWN
            )
        
        # This wasn't in the state diagram, but it was in the actual document
        # Set the state of the elevator to IDLE once all operations have been completed.
        else:
            return self._set_state(ElevatorState.IDLE)

        return self.state

    def emergency_trigger(self):
        """Handle the `emergency_trigger` input."""
        if self.state in {ElevatorState.EMERGENCY_STOP, ElevatorState.OUT_OF_SERVICE}:
            raise InvalidTransitionError(f"emergency_trigger is not valid from {self.state.value}.")

        self.target_floor = None
        self.direction = None
        return self._set_state(ElevatorState.EMERGENCY_STOP)

    def maintenance(self):
        """Handle the `maintenance` input."""
        if self.state != ElevatorState.EMERGENCY_STOP:
            raise InvalidTransitionError(f"maintenance is only valid from Emergency_Stop, not {self.state.value}.")
        return self._set_state(ElevatorState.OUT_OF_SERVICE)

    def reset(self):
        """Handle the `reset` input."""
        if self.state in {ElevatorState.EMERGENCY_STOP, ElevatorState.OUT_OF_SERVICE}:
            return self._set_state(ElevatorState.IDLE)

        raise InvalidTransitionError(f"reset is only valid from Emergency_Stop or Out_of_Service, not {self.state.value}.")

    def is_accepting(self):
        return self.state in self.F

    def status(self):
        return {
            "state": self.state.value,
            "current_floor": self.current_floor,
            "target_floor": self.target_floor,
            "direction": self.direction,
            "pending_requests": list(self.requests),
            "accepting": self.is_accepting(),
        }

    def __repr__(self):
        return f"Elevator(state={self.state.value}, floor={self.current_floor})"