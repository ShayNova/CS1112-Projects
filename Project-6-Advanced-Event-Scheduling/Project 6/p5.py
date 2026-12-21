# p5.py
# Project 5
#   Classes Event, Schedule
#   Function create_schedule
"""
This code focuses on object-oriented programming in order to
schedule events given the needs of the events and constraints
on the scheduling time window.
"""

import numpy as np
import matplotlib.pyplot as plt
from interval import Interval


# ===========================================================================
# Event Class
# ===========================================================================

class Event:
    '''
    An instance represents an event to be scheduled.

    Instance attributes:
        _id         : (int)   the id of the event [hidden]
        duration    : (int)   the duration of the event
        importance  : (float) the importance of the event; lower is less important
        available   : (Interval) the time window within which the event can be scheduled
        scheduled_time : (int or None) the start time at which the event is scheduled;
                         None if the event is not yet scheduled
    '''

    def __init__(self, start, end, duration, importance, event_id):
        '''
        Initializes an instance of Event.  scheduled_time is initialized to None.

        Parameters:
            start      : (int)   earliest time the event can start
            end        : (int)   latest time the event can end
            duration   : (int)   duration of the event
            importance : (float) importance of the event
            event_id   : (int)   id of the event
        '''
        self.available = Interval(start, end)
        self.duration = duration
        self.importance = importance
        self._id = event_id
        self.scheduled_time = None
        


    # -----------------------------------------------------------------------
    # Getters / setters
    # -----------------------------------------------------------------------

    def get_id(self):
        '''
        Returns (int) the id of the event
        '''
        return self._id
    

    def set_scheduled_time(self, t):
        '''
        Sets the time that this event is scheduled for to t (int).
        '''
        self.scheduled_time = t


    def unschedule(self):
        '''
        Unschedules this event (sets scheduled_time to None)
        '''
        self.scheduled_time = None


    def priority_score(self):
        '''
        Returns (float) the ratio of importance to duration.
        Higher means the event is more 'worth it' per unit of time.
        '''
        return self.importance/self.duration


    # -----------------------------------------------------------------------
    # Scheduling logic
    # -----------------------------------------------------------------------

    def can_fit(self, interval):
        '''
        Returns True if this event can be scheduled within the given interval;
        False otherwise.

        Parameter interval: (Interval) the interval to check against
        '''
        overlap = self.available.overlap(interval) 
        if overlap is not None: # account for None in Interval method
            width = overlap.get_width()
            if width >= self.duration: # event duration should fit into overlap width
                return True
            else:
                return False
        else:
            return False


    def earliest_time(self, possible_interval):
        '''
        Returns (numeric) the earliest time this event can start within
        possible_interval.  Returns np.inf if it cannot be scheduled there.

        Parameter possible_interval: (Interval)
        '''
        fit = self.can_fit(possible_interval)
        if fit:
            return max(self.available.left, possible_interval.left) # larger left point is earliest time
        else:
            return np.inf


    def total_span(self): 
        '''
        Returns (int) the total time span occupied by this event once scheduled.
        For a regular Event this is just duration.
        '''
        return self.duration


    def conflicts_with(self, other):
        '''
        Returns True if this event and other are both scheduled and their
        scheduled time intervals overlap; False otherwise.

        Parameter other: (Event)
        '''
        if self.scheduled_time is None or other.scheduled_time is None:
            return False
        my_slot    = Interval(self.scheduled_time,
                              self.scheduled_time + self.duration)
        other_slot = Interval(other.scheduled_time,
                              other.scheduled_time + other.duration)
        return my_slot.overlap(other_slot) is not None


    # -----------------------------------------------------------------------
    # Operator overloading
    # -----------------------------------------------------------------------

    def __lt__(self, other):
        '''
        Returns True if this event has lower importance than other; False otherwise.
        Allows: event1 < event2  and  sorted(event_list)
        '''
        if self.importance != other.importance:
            return self.importance < other.importance
        else:
            return self._id < other._id


    def __str__(self):
        '''
        Returns (str) a string representation including id, importance, duration,
        and--if scheduled--the start and end time.
        '''
        if self.scheduled_time is not None:
            message = f"Event ID={self._id}, Importance={self.importance}, Duration={self.duration}\n"
            message += f"Scheduled for time {self.scheduled_time} to {self.scheduled_time + self.duration}"
            return message
        else:
            message = f"Event ID={self._id}, Importance={self.importance}, Duration={self.duration}"
            return message


    # -----------------------------------------------------------------------
    # Graphics
    # -----------------------------------------------------------------------

    def draw(self, ax):
        '''
        Draws the event on axes ax.

        Always draws an unfilled (white) rectangle with black border spanning
        the available interval.  If scheduled, also draws a magenta filled
        rectangle over the scheduled time slot; opacity reflects importance.

        Both rectangles are vertically centered around the event's id.

        Parameter ax: matplotlib axes
        '''
        # draw available interval
        ax.barh(self._id, self.available.get_width(), left=self.available.left, edgecolor="black", fill=False)
        
        # draw scheduled interval if applicable
        if self.scheduled_time is not None:
            ax.barh(self._id, self.duration, left=self.scheduled_time, edgecolor="black", color ="magenta", alpha=self.importance)

# ===========================================================================
# Schedule Class
# ===========================================================================

class Schedule:
    '''
    An instance represents a schedule with a time window and a list of events.

    Instance attributes:
        sname      : (str)      the name of the schedule
        window     : (Interval) the time window within which events are scheduled
        event_list : (list of Event) events to be scheduled; some may not fit
    '''

    def __init__(self, start, end, name):
        '''
        Initializes an instance of Schedule with an empty event_list as [].

        Parameters:
            start : (int) start of the schedule window
            end   : (int) end of the schedule window
            name  : (str) name of the schedule
        '''
        self.window = Interval(start, end)
        self.sname = name
        self.event_list = []

    # -----------------------------------------------------------------------
    # Adding / removing events
    # -----------------------------------------------------------------------

    def add_event(self, event):
        '''
        Appends event to this schedule's event_list.

        Parameter event: (Event)
        '''
        self.event_list.append(event)


    def find_event(self, event_id):
        '''
        Returns the Event in event_list whose id matches event_id, or None if
        no such event exists.

        Parameter event_id: (int)
        '''
        for i in range(len(self.event_list)):
            if event_id == self.event_list[i].get_id():
                return self.event_list[i]
        return None # if the loop is exited, then the event is not in the list


    # -----------------------------------------------------------------------
    # Core scheduling heuristic
    # -----------------------------------------------------------------------

    def schedule_events(self):
        '''
        Schedules events from event_list within the schedule window using a
        greedy heuristic: repeatedly schedule the earliest unscheduled event
        that fits in the remaining window, breaking ties by priority_score.
        '''
        # unschedule all events
        for event in self.event_list:
            event.unschedule()
            
        # set up new Interval object for remaining window
        remaining_window = Interval(self.window.left, self.window.right)
        
        condition = True
        while condition:
            # initialize and reset variables to track events
            earliest = np.inf           # earliest time
            highest_priority = -np.inf  # highest priority score
            best_event = None           # event that satisfies the requirements best
            # search for best event 
            for event in self.event_list:
                # check if event is unscheduled
                if event.scheduled_time is None:
                    current_time = event.earliest_time(remaining_window) # initialize event earliest time 
                    current_priority = event.priority_score()            # initialize event priority score 
                    # reassign best values throughout search
                    if current_time < earliest: 
                        earliest = current_time
                        highest_priority = current_priority
                        best_event = event
                    elif current_time == earliest and current_priority > highest_priority:
                        if current_time != np.inf:
                            earliest = current_time
                            highest_priority = current_priority
                            best_event = event
            if best_event is not None:
                # schedule event then update remaining window
                best_event.set_scheduled_time(earliest)
                remaining_window.left = earliest + best_event.total_span()
            # if best event is scheduled, we've finished searching
            else:
                condition = False



    # -----------------------------------------------------------------------
    # Conflict detection and resolution
    # -----------------------------------------------------------------------

    def get_scheduled_events(self):
        '''Returns (list of Event) all events in event_list that are scheduled.'''
        result = []
    
        for e in self.event_list:
            if e.scheduled_time is not None:
                result.append(e)
        
        return result


    def find_conflicts(self):
        '''
        Returns (list of tuples) all pairs of scheduled events that conflict
        (i.e. their scheduled intervals overlap).

        Each element of the returned list is a tuple (event_a, event_b) where
        event_a.conflicts_with(event_b) is True.

        Delegates conflict checking to Event.conflicts_with so that Schedule
        does not need to know about Interval directly.
        '''
        result = []
        scheduled = self.get_scheduled_events() # initialize scheduled events
            
        for i in range(len(scheduled)-1):
            for j in range(len(scheduled)):
                if j > i: # don't compare same or lower indexes
                    if scheduled[i].conflicts_with(scheduled[j]):
                        conflict = (scheduled[i], scheduled[j])
                        result.append(conflict)
                
        return result



    def resolve_conflicts(self):
        '''
        Resolves all scheduling conflicts by unscheduling the less important
        event in each conflicting pair.
        '''
        conflicts = self.find_conflicts() # initialize conflicted events
        
        for conflict in conflicts:
            # verify events are scheduled
            if conflict[0].scheduled_time is not None and conflict[1].scheduled_time is not None:
                if conflict[0].priority_score() > conflict[1].priority_score():
                    conflict[1].unschedule()
                else:
                    conflict[0].unschedule()


    # -----------------------------------------------------------------------
    # Graphics and print representation
    # -----------------------------------------------------------------------

    def draw(self):
        '''
        Draws all events in the schedule. Saves figure to 'schedule.png'.
        '''
        # Set figure window size, axis limits, y tickmarks
        max_id = self.event_list[-1].get_id()
        fig, ax = plt.subplots(figsize=(10, max(6, max_id / 3)))
        ax.set_xlim(self.window.left, self.window.right)
        ax.set_yticks(range(max_id + 1))

        plt.title(self.sname)
        plt.xlabel("Time")
        plt.ylabel("Event ID")
        
        for event in self.event_list:
            event.draw(ax)
        
        plt.savefig("schedule.png")
        plt.close(fig) # save resources by closing figure


    def print_selection(self, select='all'):
        '''
        Prints events from event_list according to select.

        Parameter select: (str) 'all' | 'scheduled' | 'unscheduled'
        '''
        for e in self.event_list:
            if select == 'scheduled' and e.scheduled_time is not None:
                print(e)
            elif select == 'unscheduled' and e.scheduled_time is None:
                print(e)
            elif select == 'all':
                print(e)


# ===========================================================================
# create_schedule  (handles "e" lines only)
# ===========================================================================

def create_schedule(file_path, start, end, name):
    '''
    Returns a Schedule built from the event data in file_path.

    Reads lines of the form:
        e, event_id, start_avail, end_avail, duration, importance

    Instantiates Event objects, adds them to a Schedule, schedules the events,
    draws the schedule, and returns it.

    Parameters:
        file_path : (str) path to the data file
        start     : (int) start of the schedule window
        end       : (int) end of the schedule window
        name      : (str) name of the schedule
    '''
    s = Schedule(start, end, name)
    with open(file_path, 'r') as fileobj:
        lines = fileobj.readlines() # lines is a list of strings,
                                    # each string is one line from the file

    for line in lines:
        event = line.strip().split(",")
        # convert the strings to int or float
        event_id = int(event[1])
        start1 = int(event[2])
        end1 = int(event[3])
        duration = int(event[4])
        importance = float(event[5])
        # instantiate Event object and add to schedule
        event_obj = Event(start1, end1, duration, importance, event_id)
        s.add_event(event_obj)
    
    # schedule the events
    s.schedule_events()
    
    # draw the schedule
    s.draw()
    
    return s


# ===========================================================================
# Script
# ===========================================================================

if __name__ == "__main__":
    s1 = create_schedule("eventdata_p5.txt", 0, 100, "Generated Schedule 1")
    print('---- Scheduled events ----')
    s1.print_selection('scheduled')
    print('---- Unscheduled events ----')
    s1.print_selection('unscheduled')
    