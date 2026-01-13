def area_of_rectangle(length, width):
    """Calculate the area of a rectangle."""
    if length < 0 or width  < 0:
        raise ValueError("Length and width ,ust be non-negative")
    return length*width