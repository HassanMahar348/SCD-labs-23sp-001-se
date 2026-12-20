import unittest

def to_celsius(fahrenheit):
    return (fahrenheit - 32) * 5 / 9

def to_fahrenheit(celsius):
    return (celsius * 9 / 5) + 32

class TestTemperatureConverter(unittest.TestCase):
    def test_to_celsius(self):
        '''edge cases: freezing point, boiling point, negative temperature, body temperature'''
        self.assertEqual(to_celsius(32), 0)
        self.assertEqual(to_celsius(212), 100)
        self.assertEqual(to_celsius(-40), -40)
        self.assertAlmostEqual(to_celsius(98.6), 37.0, places=1)

    def test_to_fahrenheit(self):
        '''edge cases: freezing point, boiling point, negative temperature, body temperature'''
        self.assertEqual(to_fahrenheit(0), 32)
        self.assertEqual(to_fahrenheit(100), 212)
        self.assertEqual(to_fahrenheit(-40), -40)
        self.assertAlmostEqual(to_fahrenheit(37), 98.6, places=1)

if __name__ == '__main__':
    unittest.main(verbosity=2)
