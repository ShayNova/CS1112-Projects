"""
This project builds upon the scheduling system in Project 5 in order 
to schedule different types of events.
"""
# p6.py
# Project 6
#   Subclasses: SimpleEvent, DeadlineEvent, RecurringEvent  (all extend Event)
#   Update create_schedule that handles all event types

import numpy as np
import matplotlib.pyplot as plt
from interval import Interval
from p5 import Event, Schedule   # P6 builds directly on top of P5

# ===========================================================================
# SimpleEvent — simple event with a name
# ===========================================================================

# SimpleEvent (inherits from Event)

class SimpleEvent(Event):
    """
    A SimpleEvent is a regular Event with an additional event_name attribute.
    """
    
    def __init__(self, start, end, duration, importance, event_id, event_name):
        """
        Initializes a SimpleEvent.

        Parameters:
            start      : (int)   earliest time the event is available
            end        : (int)   latest time the event can end
            duration   : (int)   duration of the event
            importance : (float) importance of the event
            event_id   : (int)   id of the event
            event_name : (str)   descriptive name 
        """
        super().__init__(start, end, duration, importance, event_id)
        self.event_name = event_name
        
        
    def draw(self, ax):
        '''
        Draws the event on axes ax.

        Always draws an unfilled (white) rectangle with black border spanning
        the available interval.  If scheduled, also draws a magenta filled
        rectangle over the scheduled time slot; opacity reflects importance.

        Both rectangles are vertically centered around the event's id with the
        event name inside the rectangles if event is scheduled.

        Parameter ax: matplotlib axes
        '''
        super().draw(ax)
        if self.scheduled_time is not None:
            x = self.scheduled_time + (self.duration/2) # place the text in
                                                        # center rectangle
            ax.text(x, self._id, self.event_name, ha="center", va="center")
            
    
    def __str__(self):
        '''
        Returns (str) a string representation including id, importance, duration,
        event name, and--if scheduled--the start and end time.
        '''
        return f"{self.event_name}: " + super().__str__()

    
# ===========================================================================
# DeadlineEvent — narrows an inherited condition
# ===========================================================================

class DeadlineEvent(Event):
    """
    A DeadlineEvent is an Event, if scheduled, must finish by a given deadline.

    It enforces two behaviors beyond a regular Event:
      - Hard constraint: cannot be scheduled if it cannot finish by the deadline.
      - Urgency priority: tighter deadlines yield higher priority scores,
        so the greedy scheduler places urgent events earlier automatically.

    Additional instance attributes:
        deadline   : (int) the event must finish at or before this time
        event_name : (str) descriptive name for this deadline event
    """

    def __init__(self, start, end, duration, importance, event_id, deadline,
                 event_name='Project'):
        """
        Initializes a DeadlineEvent.

        Parameters:
            start      : (int)   earliest time the event is available
            end        : (int)   latest time the event can end
            duration   : (int)   duration of the event
            importance : (float) importance of the event
            event_id   : (int)   id of the event
            deadline   : (int)   the event must complete by this time
            event_name : (str)   descriptive name (default 'Project')
        """
        super().__init__(start, end, duration, importance, event_id)
        self.deadline = deadline
        self.event_name = event_name

    # -----------------------------------------------------------------------
    # Overriding can_fit, earliest_time, priority_score
    # -----------------------------------------------------------------------

    def can_fit(self, interval):
        """
        Returns True if this event can be scheduled within interval AND finish
        before the deadline; False otherwise.

        Parameter interval: (Interval) the remaining scheduling window
        """
        # restrict interval to accommodate for deadline if necessary
        temp = Interval(interval.left, min(interval.right, self.deadline))
        return super().can_fit(temp)
        

    def earliest_time(self, possible_interval):
        """
        Returns the earliest feasible start time within possible_interval that
        satisfies the deadline constraint; returns np.inf if the event cannot be
        scheduled.

        Parameter possible_interval: (Interval)
        """
        # restrict interval to accommodate for deadline if necessary
        temp = Interval(possible_interval.left, 
                        min(possible_interval.right, self.deadline))
        return super().earliest_time(temp)
        

    def priority_score(self):
        """
        Returns (float) an urgency-adjusted priority score.

        Instead of importance / duration (the base class formula), a
        DeadlineEvent uses importance / slack, where slack is the latest
        possible start time (deadline - duration).  A tighter deadline
        means less slack, which means a higher score, which causes the
        greedy scheduler to place this event earlier.

        Returns np.inf if slack <= 0.
        """
        slack = self.deadline - self.duration
        if slack > 0:
            return self.importance / slack
        return np.inf

    # -----------------------------------------------------------------------
    # String representation
    # -----------------------------------------------------------------------

    def draw(self, ax):
        """
        Draws the event using Event.draw and labels the scheduled bar with
        event_name inside the rectangle when scheduled.

        Parameter ax: matplotlib axes
        """
        super().draw(ax)
        if self.scheduled_time is not None:
            x = self.scheduled_time + (self.duration/2) # place the text in
                                                        # center rectangle
            ax.text(x, self._id, self.event_name, ha="center", va="center")

            
    def __str__(self):
        """
        Appends deadline information to the base class string representation
        and prepends event name.
        """
        return (f"{self.event_name}: " + super().__str__() +
            f"\n    Deadline: {self.deadline}")


# ===========================================================================
# RecurringEvent — extends with new behavior
# ===========================================================================

class RecurringEvent(Event):
    """
    A RecurringEvent is an Event that occurs multiple times within the window,
    separated by a fixed gap.

    Additional instance attributes:
        gap       : (int) gap between the start of consecutive occurrences
        num_occurrences : (int) how many times the event repeats
        event_name      : (str) descriptive name for this recurring event
    """

    def __init__(self, start, end, duration, importance, event_id,
                 gap, num_occurrences, event_name='Course'):
        """
        Initializes a RecurringEvent.

        Parameters:
            start           : (int)   earliest time the event is available
            end             : (int)   latest time the event can end
            duration        : (int)   duration of each occurrence
            importance      : (float) importance of the event
            event_id        : (int)   id of the event
            gap             : (int)   gap between consecutive occurrence start times
            num_occurrences : (int)   total number of occurrences
            event_name      : (str)   descriptive name (default 'Course')
        """
        super().__init__(start, end, duration, importance, event_id)
        self.gap = gap
        self.num_occurrences = num_occurrences
        self.event_name = event_name

    # -----------------------------------------------------------------------
    # New method: get_occurrences
    # -----------------------------------------------------------------------

    def get_occurrences(self, window):
        """
        Returns (list of int) the earliest valid start times for all 
        occurrences of this event within window, spaced by gap.

        Returns an empty list if not enough consecutive slots fit.

        Parameter window: (Interval) the interval to check within
        """
        times = []
        intersection = self.available.overlap(window)
        
        # loop through each occurrence
        if intersection is not None:
            for event in range(self.num_occurrences):
                end_time = intersection.left + self.duration
                if end_time <= intersection.right:
                    times.append(intersection.left)
                    # update intersection.left to reflect added gap
                    intersection.left += self.gap
                else:
                    return []
        else:
            return []
        
        return times
            

    # -----------------------------------------------------------------------
    # Overriding can_fit, earliest_time, total_span, get_scheduled_slots
    # -----------------------------------------------------------------------


    def can_fit(self, interval):
        """
        Returns True if all num_occurrences slots fit within interval.

        Parameter interval: (Interval)
        """
        # compare against whether get_occurrences() has a full list
        if self.get_occurrences(interval) == []:
            return False
        
        return True


    def earliest_time(self, possible_interval):
        """
        Returns the start time of the first occurrence if all occurrences fit;
        np.inf otherwise.

        Parameter possible_interval: (Interval)
        """
        early_time = self.get_occurrences(possible_interval)
        
        if early_time != []:
            # retrieve the start time by calling the first element in the list
            return early_time[0]
        
        return np.inf
    

    def total_span(self):
        """
        Returns (int) the span from the first to the end of the last occurrence.

        Overrides Event.total_span so that Schedule.schedule_events advances the
        remaining window correctly — this is the key to making schedule_events
        work without modification (polymorphism via total_span).
        """
        # span represents occurrences(-1), gap, and duration
        # includes edge case
        if self.num_occurrences == 0:
            return 0
        
        return self.gap*(self.num_occurrences-1) + self.duration


    def get_scheduled_slots(self):
        """
        Returns (list of Interval) one slot per occurrence if this event is
        scheduled; otherwise returns [].
        
        Overrides Event.get_scheduled_slots so that conflicts_with works
        correctly via polymorphism — no need to override conflicts_with.
        """
        slots = []
        if self.scheduled_time is None:
            return slots
        
        time = self.scheduled_time   # initialize time to modify local variable
        # list should be the length of occurrences
        for event in range(self.num_occurrences):
            interval = Interval(time, time + self.duration)
            # append each Interval occurrence in the list
            slots.append(interval)
            # update time to reflect added gap
            time = time + self.gap
        
        return slots

    # -----------------------------------------------------------------------
    # Graphics and string representation
    # -----------------------------------------------------------------------

    def draw(self, ax):
        """
        Draws the available window as an unfilled rectangle, then draws a
        colored rectangle for each scheduled occurrence with the event name
        inside the rectangle.

        Parameter ax: matplotlib axes
        """
        ax.barh(self.get_id(), self.available.get_width(),
                left=self.available.left, edgecolor='black', fill=False)
        
        if self.scheduled_time is not None:
            slots = self.get_scheduled_slots()
            for i in range(len(slots)):
                ax.barh(self.get_id(), self.duration, left=slots[i].left,
                        edgecolor='black', color='magenta', alpha=self.importance)
                x = slots[i].left + (self.duration/2) # place the text in the
                                                      # center of the rectangle
                ax.text(x, self._id, self.event_name, ha="center", va="center")


    def __str__(self):
        """
        Returns a string showing all scheduled occurrence times.
        """
        s = (f"{self.event_name} (Recurring Event): ID={self.get_id()}, "
             f"Importance={self.importance}, Duration={self.duration}, "
             f"Gap={self.gap}, Occurrences={self.num_occurrences}")
        if self.scheduled_time is not None:
            times = [
                f"{self.scheduled_time + i * self.gap} to "
                f"{self.scheduled_time + i * self.gap + self.duration}"
                for i in range(self.num_occurrences)
            ]
            s += "\n    Scheduled at: " + ", ".join(times)
        return s


# ===========================================================================
# create_schedule  (handles all event codes)
# ===========================================================================

def create_schedule(file_path, start, end, name):
    """
    Returns a Schedule built from the event data in file_path.

    Reads lines of the following forms:
        e, id, start, end, duration, importance
        s, id, start, end, duration, importance[, event_name]
        d, id, start, end, duration, importance, deadline[, event_name]
        r, id, start, end, duration, importance, gap, num_occurrences[, event_name]

    Instantiates the appropriate Event subclass for each line, adds it to a
    Schedule, schedules the events, draws the schedule, and returns it.

    Parameters:
        file_path : (str) path to the data file
        start     : (int) start of the schedule window
        end       : (int) end of the schedule window
        name      : (str) name of the schedule
    """
    s = Schedule(start, end, name)
    with open(file_path, 'r') as fileobj:
        lines = fileobj.readlines()

    for oneline in lines:
        parts = oneline.strip().split(",")
        if parts[0] == 'e':
            event = Event(int(parts[2]), int(parts[3]), int(parts[4]), 
                          float(parts[5]), int(parts[1]))
            s.add_event(event)
        if parts[0] == 's':
            event = SimpleEvent(int(parts[2]), int(parts[3]), int(parts[4]), 
                            float(parts[5]), int(parts[1]), parts[6].strip())
            s.add_event(event)
        # accommodate if file doesn't have an event name
        if parts[0] == 'd':
            if len(parts) == 8:
                event_name = parts[7].strip()
            else:
                event_name = "Project"
            event = DeadlineEvent(int(parts[2]), int(parts[3]), int(parts[4]), 
                            float(parts[5]), int(parts[1]), int(parts[6]),
                            event_name)
            s.add_event(event)
        if parts[0] == 'r':
            if len(parts) == 9:
                event_name = parts[8].strip()
            else:
                event_name = "Course"
            event = RecurringEvent(int(parts[2]), int(parts[3]), int(parts[4]), 
                            float(parts[5]), int(parts[1]), int(parts[6]), 
                            int(parts[7]), event_name)
            s.add_event(event)

    s.schedule_events()
    s.draw()
    return s


# ===========================================================================
# Script
# ===========================================================================

if __name__ == "__main__":
    s1 = create_schedule("eventdata_p6.txt", 0, 100, "Generated Schedule P6")
    print('---- Scheduled events ----')
    s1.print_selection('scheduled')
    print('---- Unscheduled events ----')
    s1.print_selection('unscheduled')