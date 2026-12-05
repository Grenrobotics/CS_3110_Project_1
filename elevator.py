class Elevator:
    def __init__(self):
        self.floor_num = 1
        self.door_open = False

        # NUMBER of floors is SUBJECT to change
        self.arr_floors = [1,2,3,4,5,6,7,8,9,10,11,12]

        # Maintenance is SYNONYMOUS with OUT OF SERVICE state
        self.in_maintenance = False
        self.in_emergency_stop = False

        # either up or down
        self.floor_request = None
        self.is_idle = True
        self.in_service = True

    def reset(self) -> None: 
        if self.in_emergency_stop:
            self.in_service = False
        elif not self.in_emergency_stop and not self.in_service:
            self.is_idle = True
        else:
            pass

    def open_door(self) -> None:
        self.door_open = True

    def close_door(self) -> None:
        self.door_open = False

    def move_elevator(self, direction) -> None:
        # The elevator can MOVE in two ways:
        # 1. The person is in elevator lobby and needs to call the elevator
        # 2. Person is INSIDE an elevator and wants to choose a specific floor (floor_request = floor number).
        self.is_idle = False
        if direction.lower() == "up" or direction.lower() == "down":
            self.floor_request = direction.lower()
            return "Elevator is going " + direction
        else:
            return "INVALID input!"

    def emergency_trigger(self) -> None:
        if self.floor_request == "up" or self.floor_request == "down" or not self.door_open:
            self.in_emergency_stop = True
            

    def arrive_at_floor(self, new_floor) -> None:
        if self.floor_request == "up" or self.floor_request == "down":
            self.floor_num = new_floor