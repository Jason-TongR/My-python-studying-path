"""Evaluation functions for adversarial 2048: estimates of how good a state is for the player,
used where the search stops before the end of the game (part B).

The utility of a terminal state is 1 (the player won) or -1 (it lost). An evaluation must be
strictly between -1 and 1, so that the search always prefers a real win to any estimate, and any
estimate to a real loss.
"""
import math

from problems.game2048 import State, empty_cells

#import the function max_title
from problems.game2048 import max_tile


def empty_cells_evaluation(state: State) -> float:
    """Given: the fraction of the cells that are empty. More room means more freedom to move,
    and fewer ways to lose. Always in [0, 1)."""
    b = state.board
    return len(empty_cells(b)) / (len(b) * len(b[0]))


def my_evaluation(state: State) -> float:
    """Your evaluation function: an estimate of how good state is for the player, strictly
    between -1 and 1. Use what you know about the game (experienced 2048 players keep their
    largest tile in a corner and their rows and columns ordered, for example), and make it fast:
    the search calls it at every leaf."""

    return (corner_bonus(state) * 0.2 + empty_cells_evaluation(state) * 0.7 
            - cannotmergeppunish(state) * 0.4 - monotonypunish(state) * 0.5)
   

# This is an helper function
def corner_bonus(state : State) -> float :

    """
     if there exist one maximum value of the board in the corner ,
        then we give the bonus 1 ,
     if not 
        we don't give the bonus
    """

    b = state.board
    # to get the maximum value in the whole board
    greatest_value = max_tile(b)
    # in this case , the borad is an empty borad , no number in the corner
    if greatest_value == 0 :
        return 0.0

    # this list is to store the coner value , we have four coner , so this list has only 4 value
    corner_value = []

    high_of_board = len(b)

    length_of_board = len(b[0])

    # add the value of four coner in the board
    corner_value.append(b[0][0])
    corner_value.append(b[0][length_of_board-1])
    corner_value.append(b[high_of_board-1][0])
    corner_value.append(b[high_of_board-1][length_of_board-1])

    if greatest_value in corner_value :
        return 1.0
    else :
        return 0.0


def cannotmergeppunish(state: State) -> float:
    """We take two cells that are adjacent but cannot merge as a punishment.
    Each punishment score is log_2(A) - log_2(B)
    """
    b = state.board
    rows, cols = len(b), len(b[0])
    pairs = (rows - 1) * cols + rows * (cols - 1)
    if max_tile(b) == 0 or pairs == 0:
        return 0.0
    greatest_value = math.log2(max_tile(b))
    num, p = 0, 0.0
    for i in range(rows):
        for j in range(cols - 1):
            if b[i][j] and b[i][j + 1]: # both has values
                num += 1
                p += abs(math.log2(b[i][j]) - math.log2(b[i][j + 1])) / greatest_value
    for i in range(rows - 1):
        for j in range(cols):
            if b[i][j] and b[i + 1][j]: # both has values
                num += 1
                p += abs(math.log2(b[i][j]) - math.log2(b[i + 1][j])) / greatest_value
    return p / pairs

def monotonypunish(state: State) -> float:
    """If cells in a row or a column is not in monotony, it will be punished
    """
    b = state.board
    rows, cols = len(b), len(b[0])
    pairs = (rows - 1) * cols + rows * (cols - 1)
    if max_tile(b) == 0 or pairs == 0:
        return 0.0
    greatest_value = math.log2(max_tile(b))
    p = 0.0
    for i in range(rows):
        dec_cost, inc_cost = 0, 0
        for j in range(cols - 1):
            a = 0 if b[i][j] == 0 else math.log2(b[i][j])
            c = 0 if b[i][j + 1] == 0 else math.log2(b[i][j + 1])
            inc_cost += max(0, a - c)
            dec_cost += max(0, c - a)
        p += min(inc_cost, dec_cost)
    for j in range(cols):
        dec_cost, inc_cost = 0, 0
        for i in range(rows - 1):
            a = 0 if b[i][j] == 0 else math.log2(b[i][j])
            c = 0 if b[i + 1][j] == 0 else math.log2(b[i + 1][j])
            inc_cost += max(0, a - c)
            dec_cost += max(0, c - a)
        p += min(inc_cost, dec_cost)
    return p / greatest_value / pairs / 0.5
