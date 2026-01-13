import pytest
from geometry import area_of_rectangle

def test_area_normal():
    assert area_of_rectangle(5, 10) == 50

def test_area_zero():
    assert area_of_rectangle(0, 10) == 0

def test_area_negative_length():
    with pytest.raises(ValueError):
        area_of_rectangle(-5, 10)

def test_area_negavtive_width():
    with pytest.raises(ValueError):
        area_of_rectangle(5, -10)