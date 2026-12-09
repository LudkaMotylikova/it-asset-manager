from abc import ABC, abstractmethod
from decimal import Decimal

# Abstract Base Class -> parent class
class AssetValuation(ABC):

    @abstractmethod
    def calculate_value(self, price: Decimal, age: int) -> Decimal:
        pass

class LaptopValuation(AssetValuation):

    def calculate_value(self, price: Decimal, age: int) -> Decimal:
        return price * Decimal("0.75") ** age


class MonitorValuation(AssetValuation):

    def calculate_value(self, price: Decimal, age: int) -> Decimal:
        return price * Decimal("0.90") ** age


class TabletValuation(AssetValuation):

    def calculate_value(self, price: Decimal, age: int) -> Decimal:
        return price * Decimal("0.70") ** age
    
# Simple Factory Pattern   
# based on category of asset creates and returns object of correct class
class ValuationFactory:

    @staticmethod
    def get_valuation(category: str) -> AssetValuation:
        valuations = {  # valuation - dictionary
            "LAPTOP": LaptopValuation,
            "MONITOR": MonitorValuation,
            "TABLET": TabletValuation,
        }

        return valuations[category]() # it will chose the correct class and creates its instance (object)