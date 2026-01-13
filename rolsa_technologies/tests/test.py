import unittest
from rolsa.my_calculations import Calculations


class TestCalculations(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.calculation = Calculations(10, 5)
# for each test the function name should start with "test"
    def test_sum(self):
         self.assertEqual(self.calculation.get_sum(), 15, "The sum is wrong") ## 15 is the expected result, is the the sum is not 15 it will output "The quotient is wrong" 
         
    def test_diff(self):
         self.assertEqual(self.calculation.get_diff(), 5, "The difference is wrong")
         
    def test_product(self):
         self.assertEqual(self.calculation.get_product(), 50, "The product is wrong")
         
    def test_quotient(self): 
         self.assertEqual(self.calculation.get_quotient(), 2, "The quotient is wrong") 
         
         
    
    if __name__ =='__main__':
        unittest.main()
         