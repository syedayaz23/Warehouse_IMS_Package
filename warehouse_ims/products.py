
from abc import ABC, abstractmethod
import os

API_KEY = os.getenv("API_KEY")

class Location:
    def __init__(self, aisle, shelf):
        self.aisle = aisle
        self.shelf = shelf

    def get_code(self):
        return f'Zone-{self.aisle}-Rack{self.shelf}'


class BaseProduct(ABC):
    def __init__(self, sku, name, price):
        self.sku = sku
        self.name = name
        self.price = price

    @abstractmethod
    def calculate_tax(self):
        pass


class StockItem(BaseProduct):
    def __init__(self, sku, name, price, qty, aisle, shelf):
        super().__init__(sku, name, price)
        self._qty = max(0, qty)
        self.location = Location(aisle, shelf)

    def calculate_tax(self):
        return self.price * 0.18


if __name__ == '__main__':
    p = StockItem('SKU-99', 'Router', 4500.0, 10, 'A', '4')
    print(f'Product: {p.name} | Location: {p.location.get_code()} | Tax: Rs. {p.calculate_tax()}')

    # TC02: Negative Quantity Test
    item2 = StockItem('SKU-100', 'Mouse', 500, -5, 'B', '2')
    print("TC02 Negative Quantity:", item2._qty)

    # TC03: Abstract Class Test
    try:
        obj = BaseProduct('SKU-101', 'Test', 100)
    except TypeError:
        print("TC03: TypeError - Abstract class cannot be instantiated")
