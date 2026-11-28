class Body:
    def __init__(self, mass: float, heat_capacity: float, temperature: float) -> None:
        if mass > 0 and heat_capacity > 0 and temperature >= 0:
            self.mass = mass
            self.heat_capacity = heat_capacity
            self.temperature = temperature
        else:
            raise ValueError(
                "Invalid parameters: mass and heat capacity must be > 0, temperature >= 0."
            )

    def add_heat(self, delta_q: float) -> float:
        delta_t = delta_q / (self.mass * self.heat_capacity)
        self.temperature += delta_t
        return self.temperature


if __name__ == "__main__":
    body = Body(100, 0.15, 200)
    print(body.add_heat(20))
    print(body.add_heat(-40))