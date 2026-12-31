"""Stands for gpiozero in a bench script (T-0546): a pin is low when the test's file says so (`sitecustomize.world`)."""
from sitecustomize import world


class InputDevice:
    def __init__(self, pin, pull_up=False):
        self.pin, self.pull_up = pin, pull_up

    @property
    def value(self) -> int:
        return int((self.pin in world()["low"]) == bool(self.pull_up))       # with the pull-up, 1 is a low pin

    def close(self) -> None:
        pass
