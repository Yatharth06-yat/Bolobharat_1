import random
from typing import Optional
from integrations.base import BaseIntegration, ProviderMode, RideFareEstimate


class RideIntegration(BaseIntegration):
    def __init__(self, code: str, name: str, mode: ProviderMode = ProviderMode.DEMO):
        super().__init__(code, name, "ride", mode)

    def get_estimates(self, pickup: str, destination: str) -> list[RideFareEstimate]:
        """Calculates realistic ride options based on pickup and destination."""
        # Calculate simulated distance based on string lengths if not coordinates
        dist = 8.5
        if "airport" in destination.lower() or "airport" in pickup.lower():
            dist = 18.0
        elif "station" in destination.lower() or "railway" in destination.lower():
            dist = 6.0
        elif "super corridor" in destination.lower() or "tcs" in destination.lower():
            dist = 12.0

        estimates = []
        if self.code == "ola":
            estimates.extend([
                RideFareEstimate(self.code, self.name, "Ola Auto", round(40 + dist * 14), 3, dist, self.mode.value),
                RideFareEstimate(self.code, self.name, "Ola Mini", round(60 + dist * 18), 4, dist, self.mode.value),
                RideFareEstimate(self.code, self.name, "Ola Prime Sedan", round(90 + dist * 22), 6, dist, self.mode.value),
            ])
        elif self.code == "uber":
            estimates.extend([
                RideFareEstimate(self.code, self.name, "Uber Auto", round(38 + dist * 14.5), 2, dist, self.mode.value),
                RideFareEstimate(self.code, self.name, "Uber Go", round(55 + dist * 17.5), 4, dist, self.mode.value),
                RideFareEstimate(self.code, self.name, "Uber Premier", round(95 + dist * 23), 5, dist, self.mode.value),
            ])
        elif self.code == "rapido":
            estimates.extend([
                RideFareEstimate(self.code, self.name, "Rapido Bike", round(25 + dist * 9), 2, dist, self.mode.value),
                RideFareEstimate(self.code, self.name, "Rapido Auto", round(35 + dist * 13.5), 3, dist, self.mode.value),
            ])
        return estimates


class OlaAdapter(RideIntegration):
    def __init__(self):
        super().__init__("ola", "Ola Cabs", ProviderMode.DEMO)


class UberAdapter(RideIntegration):
    def __init__(self):
        super().__init__("uber", "Uber", ProviderMode.DEMO)


class RapidoAdapter(RideIntegration):
    def __init__(self):
        super().__init__("rapido", "Rapido", ProviderMode.DEMO)
