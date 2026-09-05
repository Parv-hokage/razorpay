class Catalogue:

    def __init__(self):
        self.products = {}

    def add_product(self, name, data):
        self.products[name] = data

    def get_product(self, name):
        return self.products.get(name)

    def clear(self):
        self.products = {}
