import unittest
from geometry import gap,protected
from calculate import calculate
from resolve import *
class Unit(unittest.TestCase):
    def test_edges(self):
        self.assertAlmostEqual(gap((0,0),(3,0),.2,(1,1),(1,1),.4),.7)
        self.assertLess(gap((0,0),(3,0),.2,(1,-1),(1,1),.2),0)
        self.assertTrue(protected((0,0),(3,0),.2,(1,-1,2,1)))
        self.assertFalse(protected((0,3),(3,3),.2,(1,-1,2,1)))
    def test_math(self):
        self.assertEqual(calculate('divider',4,1000,1000,1e-9)['V'],2)
        self.assertEqual(calculate('buck',12,6,2,1e-4,1e5)['D'],.5)
        with self.assertRaises(ValueError):calculate('buck',5,6,2,1e-4,1e5)
    def test_denied(self):
        with self.assertRaises(ValueError):local('../Skills/SKILL.md')
        with self.assertRaises(KeyError):resolve('auto')
        with self.assertRaises(ValueError):resolve('change-analysis',True)
        with self.assertRaises(ValueError):yaml.load('x: 1\nx: 2',Loader=Unique)
