"""
LogiTrans Logistics - Object-Oriented Fleet Management Prototype
================================================================

This program models a rental fleet made up of passenger cars and heavy
cargo trucks. It demonstrates the four pillars of object-oriented
programming:

    1. Abstraction   - Vehicle is an abstract base class (Task 1)
    2. Encapsulation - the daily rate is private and validated (Task 2)
    3. Inheritance   - PassengerCar and CargoTruck extend Vehicle (Task 3)
    4. Polymorphism  - each subclass bills in its own way, and one
                       function processes a mixed fleet (Task 4)

Run the file directly to see the demonstration:

    python fleet_management.py
"""

from abc import ABC, abstractmethod


# =============================================================================
# TASK 1 + TASK 2: ABSTRACT BASE CLASS WITH ENCAPSULATED DAILY RATE
# =============================================================================

class Vehicle(ABC):
    """
    Abstract base class for every vehicle in the LogiTrans fleet.

    It stores the attributes that all vehicles share (vehicle_id and model)
    and keeps the daily rental rate private. Because it contains an abstract
    method, Python will not allow a Vehicle object to be created directly.
    """

    def __init__(self, vehicle_id, model, daily_rate):
        """
        Set up the attributes common to all vehicles.

        Args:
            vehicle_id (str): Unique identifier, for example "C101".
            model (str): Vehicle model name, for example "Toyota Corolla".
            daily_rate (float): Base rental price per day. Must be > 0.0.

        Raises:
            ValueError: If daily_rate is less than or equal to 0.0.
        """
        self.vehicle_id = vehicle_id
        self.model = model
        # The rate is stored in the private attribute __daily_rate. Going
        # through the setter means even the constructor cannot accept a
        # bad rate.
        self.set_daily_rate(daily_rate)

    # --- Encapsulation (Task 2) ---------------------------------------------

    def get_daily_rate(self):
        """Return the daily rental rate (the private value is read-only
        from outside unless set_daily_rate is used)."""
        return self.__daily_rate

    def set_daily_rate(self, value):
        """
        Change the daily rental rate after checking that it is valid.

        Args:
            value (float): The new daily rate.

        Raises:
            ValueError: If value is less than or equal to 0.0.
        """
        if value <= 0.0:
            raise ValueError(
                f"Daily rate must be greater than 0.0 (received {value})."
            )
        self.__daily_rate = value

    # --- Abstraction (Task 1) -----------------------------------------------

    @abstractmethod
    def calculate_rental_cost(self, days):
        """
        Return the total rental cost for the given number of days.

        Every subclass MUST override this method with its own billing rule.
        """

    # --- Sorting support (Task 4) -------------------------------------------

    def __lt__(self, other):
        """
        Compare two vehicles by daily rate so that sorted() and list.sort()
        order a fleet from the cheapest to the most expensive rate.

        If the other object has no daily rate, NotImplemented is returned
        so that Python can raise its normal comparison error.
        """
        try:
            return self.get_daily_rate() < other.get_daily_rate()
        except AttributeError:
            return NotImplemented


# =============================================================================
# TASK 3: INHERITANCE - SUBCLASSES OF VEHICLE
# =============================================================================

class PassengerCar(Vehicle):
    """A passenger car, billed according to the number of seats it has."""

    SEAT_FEE = 15.0  # extra charge per seat for the whole rental

    def __init__(self, vehicle_id, model, daily_rate, num_seats):
        """
        Create a passenger car.

        Args:
            vehicle_id (str): Unique identifier.
            model (str): Model name.
            daily_rate (float): Base rental price per day.
            num_seats (int): Number of passenger seats.
        """
        # super().__init__ sets vehicle_id, model and the private rate.
        super().__init__(vehicle_id, model, daily_rate)
        self.num_seats = num_seats

    # --- Polymorphism (Task 4) ----------------------------------------------

    def calculate_rental_cost(self, days):
        """
        Return the rental cost of the car.

        Formula: (daily_rate x days) + (15.0 x num_seats)
        """
        return (self.get_daily_rate() * days) + (self.SEAT_FEE * self.num_seats)

    def __str__(self):
        """Return a readable one-line description of the car."""
        return (
            f"[CAR]   {self.vehicle_id:<5} {self.model:<16} "
            f"Seats: {self.num_seats:<3}  "
            f"Rate: ${self.get_daily_rate():,.2f}/day"
        )


class CargoTruck(Vehicle):
    """A heavy cargo truck, billed according to its cargo capacity."""

    TON_FEE = 50.0  # extra charge per ton of capacity for the whole rental

    def __init__(self, vehicle_id, model, daily_rate, cargo_capacity_tons):
        """
        Create a cargo truck.

        Args:
            vehicle_id (str): Unique identifier.
            model (str): Model name.
            daily_rate (float): Base rental price per day.
            cargo_capacity_tons (float): Maximum cargo load in tons.
        """
        super().__init__(vehicle_id, model, daily_rate)
        self.cargo_capacity_tons = cargo_capacity_tons

    # --- Polymorphism (Task 4) ----------------------------------------------

    def calculate_rental_cost(self, days):
        """
        Return the rental cost of the truck.

        Formula: (daily_rate x days) + (50.0 x cargo_capacity_tons)
        """
        return (self.get_daily_rate() * days) + (
            self.TON_FEE * self.cargo_capacity_tons
        )

    def __str__(self):
        """Return a readable one-line description of the truck."""
        return (
            f"[TRUCK] {self.vehicle_id:<5} {self.model:<16} "
            f"Cargo: {self.cargo_capacity_tons:>4.1f} t "
            f"Rate: ${self.get_daily_rate():,.2f}/day"
        )


# =============================================================================
# TASK 4: POLYMORPHIC FLEET PROCESSING
# =============================================================================

def generate_fleet_manifest(fleet_list, days):
    """
    Build a manifest (text report) for a mixed list of vehicles.

    The function never checks what kind of vehicle it is handling. It simply
    asks each object for its cost and its description, and Python runs the
    correct overridden method for that object. A new vehicle type can be
    added to the fleet without changing this function.

    Args:
        fleet_list (list): Vehicle objects of any subclass.
        days (int): Number of rental days.

    Returns:
        str: The formatted manifest, ending with the fleet total.
    """
    divider = "-" * 72
    lines = [f"FLEET MANIFEST - {days}-day rental", divider]
    fleet_total = 0.0

    for vehicle in fleet_list:
        cost = vehicle.calculate_rental_cost(days)  # overridden method
        fleet_total += cost
        lines.append(str(vehicle))                  # overridden __str__
        lines.append(f"        Rental cost for {days} days: ${cost:,.2f}")

    lines.append(divider)
    lines.append(f"TOTAL FOR {len(fleet_list)} VEHICLES: ${fleet_total:,.2f}")
    return "\n".join(lines)


# =============================================================================
# DEMONSTRATION
# =============================================================================

def main():
    """Run the demonstration: build, sort and print a fleet, then show the
    two required error cases."""

    # --- Build a mixed fleet (2 cars + 2 trucks) ----------------------------
    fleet = [
        CargoTruck("T201", "Volvo FH16", 180.00, 18.0),
        PassengerCar("C102", "Hyundai Tucson", 62.50, 5),
        CargoTruck("T202", "Isuzu NPR", 95.00, 4.5),
        PassengerCar("C101", "Toyota Corolla", 45.00, 5),
    ]

    print("=" * 72)
    print("1. FLEET IN ORIGINAL ORDER")
    print("=" * 72)
    for vehicle in fleet:
        print(vehicle)

    # --- Sort using the __lt__ method defined in Vehicle --------------------
    fleet.sort()

    print()
    print("=" * 72)
    print("2. FLEET SORTED BY DAILY RATE (lowest to highest)")
    print("=" * 72)
    for vehicle in fleet:
        print(vehicle)

    # --- Print the manifest for a chosen number of days ---------------------
    rental_days = 5
    print()
    print("=" * 72)
    print("3. MANIFEST")
    print("=" * 72)
    print(generate_fleet_manifest(fleet, rental_days))

    # --- Encapsulation: a valid change through the setter -------------------
    print()
    print("=" * 72)
    print("4. ENCAPSULATION: UPDATING A RATE WITH THE SETTER")
    print("=" * 72)
    first_car = fleet[0]
    print(f"Old rate for {first_car.model}: ${first_car.get_daily_rate():.2f}")
    first_car.set_daily_rate(48.00)
    print(f"New rate for {first_car.model}: ${first_car.get_daily_rate():.2f}")

    # --- Error handling example 1: ValueError -------------------------------
    print()
    print("=" * 72)
    print("5. ERROR EXAMPLE: ValueError (invalid daily rate)")
    print("=" * 72)
    try:
        first_car.set_daily_rate(0.0)  # not allowed: must be greater than 0.0
    except ValueError as error:
        print(f"ValueError caught: {error}")

    # --- Error handling example 2: TypeError --------------------------------
    print()
    print("=" * 72)
    print("6. ERROR EXAMPLE: TypeError (abstract class instantiation)")
    print("=" * 72)
    try:
        Vehicle("X000", "Generic Vehicle", 50.00)  # abstract: cannot be created
    except TypeError as error:
        print(f"TypeError caught: {error}")


if __name__ == "__main__":
    main()