from interval import Interval
import matplotlib.pyplot as plt
import numpy as np
from p5 import Event, Schedule
from p6 import SimpleEvent, DeadlineEvent, RecurringEvent


def test_simple_event():
    """Test SimpleEvent class."""
    s1 = SimpleEvent(0, 50, 5, 0.8, 99, 'Office Meeting')
    # __init__()
    assert isinstance(s1, Event), "SimpleEvent should be an Event"
    assert s1.event_name == 'Office Meeting'
    assert s1.duration == 5             # checks if inherited correctly
    
    # draw()
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.set_xlim(s1.available.left, s1.available.right)
    ax.set_yticks(range(1))
    
    s1.draw(ax)
    # searched for additional ways to test draw
    assert len(ax.patches) == 1         # number of rectangles
    assert len(ax.texts) == 0           # number of texts
    
    # __str__()
    assert 'Office Meeting' in str(s1)  # correct string implentation
    assert '99' in str(s1)
    s1.set_scheduled_time(10)
    assert 'Scheduled for time 10 to 15' in str(s1)
    
    assert s1.can_fit(Interval(0, 50))
    
    print("SimpleEvent checks passed")


def test_deadline_event():
    """Test DeadlineEvent class."""
    d1 = DeadlineEvent(0, 100, 10, 0.6, 98, 30, 'Project')
    d2 = DeadlineEvent(0, 100, 10, 0.6, 99, 70, 'Later Task')
    # __init__()
    assert isinstance(d1, Event)
    assert d2.event_name == 'Later Task'
    assert d1.duration == 10                 # checks if inherited correctly
    
    # can_fit()
    assert d1.can_fit(Interval(0, 100))      # fits: deadline 30, dur 10
    assert not d1.can_fit(Interval(25, 100)) # only 5 units before deadline
    assert d2.can_fit(Interval(60, 70))      # exact fit
    
    # earliest_time()
    assert d1.earliest_time(Interval(0, 100)) == 0        # general correctness
    assert d2.earliest_time(Interval(81, 100)) == np.inf  # Interval starting point > deadline
    assert d1.earliest_time(Interval(26, 100)) == np.inf  # doesn't fit in Interval
    
    # priority_score()
    assert d1.priority_score() == 0.03      # general correctness
    assert d2.priority_score() == 0.01
    assert d1.priority_score() > d2.priority_score()  # tighter deadline -> higher priority
    
    # draw()
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.set_xlim(d1.available.left, d1.available.right)
    ax.set_yticks(range(1))
    
    d1.draw(ax)
    assert len(ax.patches) == 1         # number of rectangles
    assert len(ax.texts) == 0           # number of texts
    
    # __str__()
    assert 'Later Task' in str(d2)  # correct string implentation
    assert '98' in str(d1)
    assert 'Deadline: 30' in str(d1)
    
    print("DeadlineEvent checks passed")


def test_recurring_event():
    """Test RecurringEvent class."""
    r1 = RecurringEvent(0, 80, 5, 0.7, 97, 15, 3, 'Course')
    # __init__()
    assert isinstance(r1, Event)
    assert r1.gap == 15
    assert r1.available.right == 80      # checks if inherited correctly
    
    # get_occurrences()
    occs = r1.get_occurrences(Interval(0, 80))
    assert occs == [0, 15, 30]           # general correctness
    assert r1.get_occurrences(Interval(10, 80)) == [10, 25, 40]
    assert r1.get_occurrences(Interval(0, 20)) == []   # empty list
    
    # can_fit()
    assert r1.can_fit(Interval(0, 80))       # all 3 occurrences fit
    assert r1.can_fit(Interval(0, 35))       # exact fit
    assert not r1.can_fit(Interval(0, 34))   # misses interval by 1
    
    # earliest_time()
    assert r1.earliest_time(Interval(0, 80)) == 0  # general correctness
    assert r1.earliest_time(Interval(24, 79)) == 24
    assert r1.earliest_time(Interval(65, 100)) == np.inf  # interval doesn't fit
    
    # total_span()
    assert r1.total_span() == 35   # (3-1)*15 + 5 = 35
    r2 = RecurringEvent(0, 50, 5, 0.4, 96, 10, 0)
    assert r2.total_span() == 0    # occurrence is zero
    r3 = RecurringEvent(0, 40, 10, 0.7, 95, 10, 3)
    assert r3.total_span() == 30   # gap is equal to duration
    
    # get_scheduled_slots()
    assert r1.get_scheduled_slots() == []
    # After scheduling, check scheduled slots
    r1.set_scheduled_time(0)
    blocks = r1.get_scheduled_slots()
    assert len(blocks) == 3
    # blocks should be [0,5], [15,20], [30,35]
    assert blocks[1].left == 15
    assert blocks[1].right == 20
    
    # draw()
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.set_xlim(r1.available.left, r1.available.right)
    ax.set_yticks(range(1))
    
    r1.draw(ax)
    assert len(ax.patches) == 4         # number of rectangles
    assert len(ax.texts) == 3           # number of texts
    
    # __str__()
    assert 'Gap=15' in str(r1)          # correct string implentation
    assert 'Occurrences=3' in str(r1)
    assert 'Scheduled at: 0 to 5' in str(r1)
    
    print("RecurringEvent checks passed")


def test_conflict_resolution():
    """Test conflict resolution with Event and Schedule."""
    s_conf = Schedule(0, 100, "Conflict Check")
    low_imp = Event(0, 60, 10, 0.3, 201)
    high_imp = Event(0, 60, 10, 0.8, 202)
    low_imp.set_scheduled_time(10)
    high_imp.set_scheduled_time(15)
    s_conf.add_event(low_imp)
    s_conf.add_event(high_imp)

    conflicts_before = s_conf.find_conflicts()
    assert len(conflicts_before) == 1, "Expected one conflict before resolution"

    s_conf.resolve_conflicts()

    conflicts_after = s_conf.find_conflicts()
    assert len(conflicts_after) == 0, "Expected no conflicts after resolution"
    assert low_imp.scheduled_time is None, "Lower-importance event should be unscheduled"
    assert high_imp.scheduled_time is not None, "Higher-importance event should remain scheduled"
    print("resolve_conflicts() check passed")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing P6 subclasses")
    print("=" * 60)

    test_simple_event()
    test_deadline_event()
    test_recurring_event()

    print("\n" + "=" * 60)
    print("Testing conflict resolution")
    print("=" * 60)

    test_conflict_resolution()

    print("\n" + "=" * 60)
    print("ALL P6 TESTS PASSED ✓")
    print("=" * 60)


if __name__ == "__main__":
    main()
