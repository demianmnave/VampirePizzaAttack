"""Basic monster model used in small examples/tests."""


class Monster:
    eats = "food"

    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> None:
        print(f"{self.name} speaks")

    def eat(self, meal: str) -> None:
        if meal == self.eats:
            print("yum")
        else:
            print("blech")
