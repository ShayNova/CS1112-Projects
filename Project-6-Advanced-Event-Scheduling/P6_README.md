# Project 6 | Advanced Event Scheduling

## Overview

Extends the scheduling system from Project 5 using inheritance and polymorphism to manage events with different scheduling requirements.

## Project Components

### 1. Event Subclasses
- `SimpleEvent`: adds a descriptive name to a standard event.
- `DeadlineEvent`: constrains scheduling according to a deadline.
- `RecurringEvent`: represents repeated event occurrences separated by a specified gap.

### 2. Extended Scheduling
- Parse multiple event types from an input file.
- Apply event-specific feasibility, occurrence, and visualization logic within the inherited scheduling system.
- Test subclass behavior and conflict resolution with assertions.

## Technical Concepts

- Class inheritance and polymorphism
- Method overriding and reusable object-oriented design
- Deadline constraints and recurring intervals
- File parsing, automated tests, and visualization

## Technologies

**Language:** Python

**Libraries:** NumPy, Matplotlib

## Run Locally

```sh
cd "Project-6-Advanced-Event-Scheduling/Project 6"
python -m pip install numpy matplotlib
python p6.py
python p6_test_script.py
```

The Project 5 module and interval helper are included here because Project 6 imports them directly. The main script loads the example event data and produces `schedule.png`.

![Example extended event schedule](Project%206/schedule.png)

## Key Takeaway

Demonstrates how inheritance and specialized behavior extend an existing computational model to more complex scheduling constraints while reusing the foundational architecture.
