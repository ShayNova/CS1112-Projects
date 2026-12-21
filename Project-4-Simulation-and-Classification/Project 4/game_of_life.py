# game_of_life.py
"""
CS1112 Project 4 Game of Life is a replicate of Conway's original simulation
with an extra rule added.

Refer to the Project 4 description for details and other helpful information.

To to see the animation, in the Spyder Python Console, type
    %matplotlib qt
to send the graphics to the qt graphical user interface.  You only need to do
this once in a session (unless you restart the kernel).

"""
import numpy as np
import matplotlib.pyplot as plt
import random


def create_world(nr, nc, data_mode):
    """
    Returns an nr-by-nc array of ints representing the game of life world
    
    Parameters
    ----------
    nr : the number of rows in the world.  An int > 5.
    
    nc : the number of columns in the world.  An int > 5.
    
    data_mode : (string) can be one of two kinds:
        
    - The string "random".  Then the initial state is to be randomly generated.
      The element at [i,j] is 1 with probability 1/(abs(i-j)+2); otherwise 0.
        
    - The string name of a plain text file storing the initial state.  If the
      world read from the file is bigger than nr-by-nc, use only the rows and
      columns of data that fit on the nr-by-nc array to be returned
    """
    
    if data_mode == "random":
        matrix = np.zeros((nr, nc), dtype=int) # generate matrix of ints
        for r in range(nr):
            for c in range(nc):
                prob = 1/(abs(r-c)+2)    # probability to generate 1
                rand = random.random()
                if rand < prob:          # if below prob, then continue (0 is inclusive)
                    matrix[r,c] = 1
                else:
                    matrix[r,c] = 0
        return matrix
    else: 
        with open(data_mode, "r") as file:
            matrix = np.loadtxt(file, "int", "#")
            matrix2 = matrix[:nr, :nc]
            return matrix2


def one_generation_later(w, add_rule):
    """
    Returns a new array representing the world matrix w after ONE generation
    according to the rules of the game of life

    Parameters
    ----------
    w : the world matrix, a 2-d array.
    
    add_rule: (bool) If True, apply extra-life-rule; 
              otherwise do not apply extra-life-rule.
    """
    wnew = w.copy()    # initialize new generation matrix
    nr, nc = wnew.shape
    
    for r in range(nr):
        for c in range(nc):
            alive = alive_neighbors(w, r, c)
            if add_rule == True: # apply extra rule when called
                if w[r,c] == 0 and alive >= 4:
                   # dead with 4+ neighbors = alive
                   # with a 40% chance
                   prob = random.random()
                   if prob < 0.4:
                       wnew[r,c] = 1
            if w[r,c] == 1 and alive < 2:
                # alive with <2 neighbors = dead
                wnew[r,c] = 0
            elif w[r,c] == 1 and 2 <= alive <= 3:
                # alive with 2-3 neighbors = alive
                wnew[r,c] = 1
            elif w[r,c] == 1 and alive > 3:
                # alive with >3 neighbors = dead
                wnew[r,c] = 0
            elif w[r,c] == 0 and alive == 3:
                # dead with 3 neighbors = alive
                wnew[r,c] = 1

    return wnew


def simulate(n, nr, nc, data_mode, add_rule, blink):
    """
    Returns the world matrix after simulating n generations of the game of life
    
    Parameters
    ----------
    n : the number of generations (steps), a non-negative int
    
    nr : the number of rows in the world.  An int > 5.
    
    nc : the number of columns in the world.  An int > 5.
    
    data_mode : (string) can be one of two things:
        
     - The string "random". Then the initial state is to be randomly generated.
     The element at [i,j] is 1 with probability 1/(abs(i-j)+2); otherwise 0.
        
     - The string name of a plain text file storing the initial state.  If the
        world read from the file is bigger than nr-by-nc, use only the rows and
        columns of data that fit on the nr-by-nc array to returned
    
    add_rule: (bool) If True, apply extra-life-rule; 
              otherwise do not apply extra-life-rule.
              
    blink : a positive float.  blink > 1 means no animation
            blink <= 1 is the blink rate of the animation, i.e., the pause time
            in seconds between generations 
    """
    if blink > 1:
        return None
    
    plt.close()              # close any currently opened figure window
    w = create_world(nr, nc, data_mode)  # initialize world
    fig, ax = plt.subplots() # get the fig and ax reference for subplot
    ax.matshow(w)            # show the values in matrix world
    ax.set_title("Generation 0")
    plt.pause(blink)         # time interval for pause
    
    for i in range(n):
        w = one_generation_later(w, add_rule)
        ax.clear()       # clear axes at end of each iteration
        ax.matshow(w)
        ax.set_title(f"Generation {i+1}")
        plt.pause(blink)
        
    return w
    
    
def alive_neighbors(w, r, c):
    """
    Returns how many alive neighbors index [r,c] has in matrix w.

    Parameters
    ----------
    w : world matrix (arr)
    r : row index of a matrix (int)
    c : column index of a matrix (int) 
    """
    alive = 0   # initialize number of alive neighbors
    nr, nc = w.shape
    
    if c > 0:
        if w[r,c-1] == 1: # left
            alive = alive + 1
        if r > 0:
            if w[r-1,c-1] == 1: # up left
                alive = alive + 1
    if c != nc - 1:
        if w[r,c+1] == 1: # right
            alive = alive + 1
        if r != nr -1:
            if w[r+1,c+1] == 1: # down right
                alive = alive + 1
    if r > 0:
        if w[r-1,c] == 1: # up
            alive = alive + 1
        if c != nc - 1:
            if w[r-1,c+1] == 1: # up right
                alive = alive + 1
    if r != nr - 1:
        if w[r+1,c] == 1: #down
            alive = alive + 1
        if c > 0:
            if w[r+1,c-1] == 1: # down left
                alive = alive + 1

    return alive



#### Script code
if __name__ == "__main__":
    # This is a convenient place to write code to test your functions 
    # individually as you develop your program!!
    
    nr= 5
    nc= 8
    add_rule= True
    world = simulate(3, nr, nc, "random", add_rule, 0.6)