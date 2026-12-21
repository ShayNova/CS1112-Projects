# Project 5 | Event Scheduling

## Overview

Develops an object-oriented scheduling system that assigns events to a time window based on duration, availability, and importance.

## Project Components

### 1. Event and Interval Modeling
- Represent event constraints using objects and time intervals.
- Evaluate whether events fit within a scheduling window and determine priority.

### 2. Schedule Construction
- Load event data from a text file and assign feasible events using a priority-based heuristic.
- Detect scheduling conflicts and resolve them by unscheduling lower-priority events.
- Visualize scheduled events with Matplotlib.

## Technical Concepts

- Object-oriented programming and encapsulation
- Interval arithmetic and constraint checking
- Priority-based scheduling and conflict detection
- File parsing, assertions, and testing
- Scientific visualization

## Technologies

**Language:** Python

**Libraries:** NumPy, Matplotlib

## Run Locally

```sh
cd "Project-5-Event-Scheduling/Project 5"
python -m pip install numpy matplotlib
python p5.py
python test_script_p5.py
```

The interval module and example event data are included. Running the main script generates `schedule.png`.

![Example event schedule](Project%205/schedule.png)

## Key Takeaway

Demonstrates how object-oriented design and heuristic algorithms can model constrained resource allocation and automated scheduling.
