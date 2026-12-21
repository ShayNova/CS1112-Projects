# Project 4 | Computational Simulation & Data Classification

## Overview

Explores two applications of scientific computing: a cellular automaton simulation and a nearest-neighbor flower classifier.

## Project Components

### 1. Game of Life
- Generate an initial two-dimensional world randomly or load a seed from a text file.
- Count living neighbors and update the world using cellular automaton rules, with an optional additional rule.
- Animate successive generations using Matplotlib.

### 2. Iris Flower Classification
- Load and clean a dataset using Pandas, filtering nonpositive feature values.
- Convert features into NumPy arrays and visualize species in two and three dimensions.
- Calculate mean features by species and implement Euclidean distance and a nearest-neighbor classifier to predict species.

## Technical Concepts

- Two-dimensional arrays and state transitions
- Randomized simulation and cellular automata
- Exploratory data analysis and data cleaning
- Scientific visualization
- Euclidean distance and nearest-neighbor classification

## Technologies

**Language:** Python, Jupyter Notebook

**Libraries:** NumPy, Pandas, Matplotlib, random

## Run Locally

From the repository root, open a terminal:

```sh
cd "Project-4-Simulation-and-Classification/Project 4"
python -m pip install numpy pandas matplotlib notebook
python game_of_life.py
jupyter notebook p4b.ipynb
```

The seed file and Iris CSV are included. The notebook preserves the original coursework. To run it from a fresh kernel, define `xdat = data[:, 0]` and `ydat = data[:, 1]` before the 2D scatter plot (TODO 6); the original cell refers to these variables before defining them. For inline notebook plots, use `%matplotlib inline` instead of `%matplotlib qt`.

## Key Takeaway

Demonstrates computational simulation, data preprocessing, and a classification algorithm implemented using fundamental Python and numerical computing techniques.
