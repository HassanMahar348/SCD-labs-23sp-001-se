import unittest


class BankAccount:
    def __init__(self):
        self.balance = 0

    def deposit(self, amount):
        if amount <= 0:
            return False
        self.balance += amount
        return True

    def withdraw(self, amount):
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        return True

    def get_balance(self):
        return self.balance


class TestBankAccount(unittest.TestCase):
    def setUp(self):
        self.account = BankAccount()

    def test_initial_balance(self):
        self.assertEqual(self.account.get_balance(), 0)

    def test_valid_deposit(self):
        self.assertTrue(self.account.deposit(500))
        self.assertEqual(self.account.get_balance(), 500)

    def test_invalid_deposit(self):
        self.assertFalse(self.account.deposit(-100))
        self.assertFalse(self.account.deposit(0))
        self.assertEqual(self.account.get_balance(), 0)

    def test_valid_withdraw(self):
        self.account.deposit(500)
        self.assertTrue(self.account.withdraw(200))
        self.assertEqual(self.account.get_balance(), 300)

    def test_invalid_withdraw(self):
        self.account.deposit(500)
        self.assertFalse(self.account.withdraw(600))
        self.assertFalse(self.account.withdraw(-50))
        self.assertFalse(self.account.withdraw(0))
        self.assertEqual(self.account.get_balance(), 500)


if __name__ == '__main__':
    unittest.main(verbosity=2)
