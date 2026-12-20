import unittest

class ShoppingCart:
    def __init__(self):
        self.items = {}
        self.discount = 0

    def add_item(self, name, price, quantity=1):
        if price <= 0 or quantity <= 0:
            return False
        if name in self.items:
            self.items[name]['quantity'] += quantity
        else:
            self.items[name] = {'price': price, 'quantity': quantity}
        return True

    def remove_item(self, name):
        if name in self.items:
            del self.items[name]
            return True
        return False

    def get_total(self):
        subtotal = sum(
            item['price'] * item['quantity'] for item in self.items.values()
        )
        return subtotal * (1 - self.discount / 100)

    def get_item_count(self):
        return sum(item['quantity'] for item in self.items.values())

    def apply_discount(self, percentage):
        if 0 <= percentage <= 100:
            self.discount = percentage
            return True
        return False

class TestShoppingCart(unittest.TestCase):
    def setUp(self):
        self.cart = ShoppingCart()

    def test_add_and_update_item(self):
        self.assertTrue(self.cart.add_item("Laptop", 1000, 1))
        self.assertTrue(self.cart.add_item("Laptop", 1000, 2))
        self.assertEqual(self.cart.get_item_count(), 3)
        self.assertEqual(self.cart.get_total(), 3000)

    def test_invalid_item(self):
        self.assertFalse(self.cart.add_item("Book", -10, 1))
        self.assertFalse(self.cart.add_item("Book", 10, 0))
        self.assertEqual(self.cart.get_item_count(), 0)

    def test_remove_item(self):
        self.cart.add_item("Mouse", 25, 2)
        self.assertTrue(self.cart.remove_item("Mouse"))
        self.assertFalse(self.cart.remove_item("Keyboard"))
        self.assertEqual(self.cart.get_item_count(), 0)

    def test_discount(self):
        self.cart.add_item("Phone", 500, 2)
        self.assertTrue(self.cart.apply_discount(20))
        self.assertEqual(self.cart.get_total(), 800)
        self.assertFalse(self.cart.apply_discount(150))
        self.assertFalse(self.cart.apply_discount(-5))

if __name__ == '__main__':
    unittest.main(verbosity=2)