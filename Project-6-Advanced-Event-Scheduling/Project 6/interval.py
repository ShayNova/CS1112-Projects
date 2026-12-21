# interval.py
"""
Interval class for Project 6
"""
class Interval:
    """
    An instance represents an interval with a left and a right endpoint.
    """

    def __init__(self, left=None, right=None):
        """
        Initializes an instance of Interval with optional endpoints.
        
        Parameters:
            left: (numeric) Left endpoint of the interval
            right: (numeric) Right endpoint of the interval
        """
        self.left = left
        self.right = right

    def get_width(self):
        """
        Returns (numeric) the width of the interval.
        """
        return self.right - self.left

    def scale(self, factor):
        """
        Scales the interval by a given factor.
        
        Parameter factor: (numeric) the value by which to scale the interval
        """
        width = self.get_width()
        self.right = self.left + width * factor

    def shift(self, shift_value):
        """
        Shifts the interval by a given value.
        
        Parameter shift: (numeric) the value by which to shift the interval
        """
        self.left += shift_value
        self.right += shift_value

    def is_in(self, other):
        """
        Returns True if the current interval is entirely within another interval;
        returns False otherwise.
        
        Parameter other: an instance of Interval
        """
        return self.left >= other.left and self.right <= other.right

    def add(self, other):
        """
        Returns a new Interval formed by adding the current interval to another.
        
        Parameter other: an instance of Interval
        """
        new_left = self.left + other.left
        new_right = self.right + other.right
        return Interval(new_left, new_right)

    def overlap(self, other):
        """
        Returns (Interval or None) the overlapping interval between the current 
        interval and another.  If there is no overlap, returns None.
        
        Parameter other: an instance of Interval
        """
        left = max(self.left, other.left)
        right = min(self.right, other.right)
        if right > left:
            return Interval(left, right)
        return None
    
    def __str__(self):
        """
        Returns (str) a string representation of the interval.
        """
        if self.left is None or self.right is None:
            return "Empty Interval"
        return f"[{self.left}, {self.right}]"
