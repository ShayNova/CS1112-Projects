import matplotlib.pyplot as plt
from interval import Interval
from p5 import Event, Schedule
import numpy as np


def test_interval():
    """Examples showing how to test the given Interval class."""
    i1 = Interval(3, 9)
    assert i1.left == 3
    assert i1.right == 9
    assert i1.get_width() == 6

    a2 = i1.overlap(Interval(5, 15))
    assert isinstance(a2, Interval)
    assert a2.left == 5
    assert a2.right == 9
    assert a2.get_width() == 4

    print("test_interval passed")


def test_event_basic():
    """Examples showing how to access Event attributes and methods."""
    e1 = Event(3, 20, 10, 0.5, 4)

    assert e1.get_id() == 4
    assert e1.duration == 10
    assert e1.importance == 0.5
    assert e1.available.right == 20
    assert e1.available.get_width() == 17
    assert e1.scheduled_time is None

    e1.set_scheduled_time(5)
    assert e1.scheduled_time == 5

    e1.unschedule()
    assert e1.scheduled_time is None

    print("test_event_basic passed")

def test_schedule_logic():
    """
    Tests schedule logic methods in Event: can_fit, earliest_time, total_span, 
    and conflicts_with. In addition, tests priority_score.
    """
    e1 = Event(4, 10, 5, 0.3, 1)
    e2 = Event(1, 30, 10, 0.7, 2)
    e3 = Event(3, 20, 3, 0.1, 3)
    
    assert e1.can_fit(Interval(3,7)) == False
    assert e2.can_fit(Interval(3,20)) == True
    assert e2.earliest_time(Interval(2,10)) == np.inf
    assert e3.earliest_time(Interval(17,20)) == 17
    assert e1.total_span() == 5
    
    e1.scheduled_time = 4
    e2.scheduled_time = 10
    e3.scheduled_time = 9
    assert e1.conflicts_with(e3) == False
    assert e2.conflicts_with(e3) == True
    
    assert e1.priority_score() == 0.3/5
    
    print("test_event_methods passed")

def test_event_call():
    """Tests operators and draw methods in Event"""
    e1 = Event(1, 30, 10, 0.7, 2)
    assert str(e1) == "Event ID=2, Importance=0.7, Duration=10"
    
    e2 = Event(3, 20, 3, 0.1, 3)
    assert (e2 < e1) == True
    assert (e1 < e1) == False
    
    e1.scheduled_time = 3
    
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.set_xlim(e1.available.left, e1.available.right)
    ax.set_yticks(range(1))
    
    e1.draw(ax)
    # searched how to test matplotlib figures using ax
    assert len(ax.patches) == 2
    
    print("test_event_call passed")

def test_schedule_basic():
    """Examples showing basic Schedule setup."""
    e1 = Event(3, 20, 10, 0.5, 4)
    s = Schedule(0, 40, "Test Schedule")

    assert s.sname == "Test Schedule"
    assert s.window.left == 0
    assert s.window.right == 40
    assert s.event_list == []

    s.add_event(e1)
    assert e1 in s.event_list
    assert len(s.event_list) == 1

    print("test_schedule_basic passed")


def test_heuristic_conflicts():
    """Tests find_event, schedule_events, and conflict methods in Schedule"""
    s = Schedule(0, 20, "Test Schedule")
    e1 = Event(0, 10, 4, 0.5, 1)
    e2 = Event(0, 20, 6, 0.9, 2)

    s.add_event(e1)
    s.add_event(e2)

    assert s.find_event(1) is e1
    assert s.find_event(3) is None

    s.schedule_events()
    assert e2.scheduled_time == 0
    assert e1.scheduled_time == 6
    assert len(s.get_scheduled_events()) == 2
    
    e3 = Event(0, 20, 4, 0.7, 3)
    e3.scheduled_time = 1
    s.add_event(e3)
    
    assert len(s.find_conflicts()) == 1

    s.resolve_conflicts()
    assert e2.scheduled_time is None
    assert e3.scheduled_time == 1
    assert len(s.find_conflicts()) == 0

    print("test_heuristic_conflicts passed")

def main():
    """Call all test functions above."""
    test_interval()

    test_event_basic()
    
    test_schedule_basic()

    test_schedule_logic()
    
    test_event_call()
    
    test_heuristic_conflicts()

    print("All tests completed")


if __name__ == "__main__":
    main()