
from dataclasses import dataclass


@dataclass
class Classroom:
    room_number: str
    capacity: int
    room_type: str

    def __post_init__(self):
        self.room_number = self.room_number.strip().upper()
        self.room_type = self.room_type.strip().lower()

        if not self.room_number:
            raise ValueError("Room number cannot be empty.")

        if self.capacity <= 0:
            raise ValueError("Room capacity must be positive.")

        if self.room_type not in ["lecture", "laboratory"]:
            raise ValueError(
                "Room type must be lecture or laboratory."
            )

    def check_capacity(self, students):
        return self.capacity >= students

    def check_room_type(self, requires_lab):
        if requires_lab:
            return self.room_type == "laboratory"

        return True

    def get_details(self):
        return {
            "room_number": self.room_number,
            "capacity": self.capacity,
            "room_type": self.room_type
        }


if __name__ == "__main__":

    room = Classroom(
        room_number="R101",
        capacity=50,
        room_type="lecture"
    )

    print("Classroom Information:")
    print(room.get_details())

    print("\nCapacity Check:")
    print(room.check_capacity(40))

    print("\nLaboratory Requirement Check:")
    print(room.check_room_type(False))
