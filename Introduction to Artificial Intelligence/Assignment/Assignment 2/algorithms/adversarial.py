"""Adversarial search, limited to a depth, for any Game (part B).

The depth is the number of moves (of either player) the search looks ahead. Where it stops, a
terminal state is worth its utility, and any other state is worth its evaluation: see
leaf_value. The functions work for any game: they use only the methods of Game.
"""
import math
from collections.abc import Iterable
from typing import Optional

from core.game import A, Evaluation, Game, S


def leaf_value(game: Game[S, A], state: S, evaluate: Evaluation[S]) -> float:
    """Given: the value of a state where the search stops: its utility if it is terminal, its
    evaluation otherwise."""
    return game.utility(state) if game.is_terminal(state) else evaluate(state)


# ------------------------------------------------------------------ minimax

def minimax(game: Game[S, A], state: S, depth: int, evaluate: Evaluation[S]) -> float:
    """The minimax value of state, looking depth moves ahead: leaf_value if state is terminal
    or depth is 0; otherwise, the largest (MAX to move) or smallest (MIN to move) minimax value
    of the states after each action, looking depth - 1 moves ahead."""

    if game.is_terminal(state) or depth == 0 :

        return leaf_value(game , state , evaluate)


    else :

        #create an empty list to store all scores
        all_possible_score = []

        # get the all possible aciton in this state
        all_possible_action = game.actions(state)

        """
        for each action in the possible actions
        we create a possible result ,
        and recursively do the minimax function.
        """ 
        for action in all_possible_action :

            possible_result = game.result(state, action)

            all_possible_score.append(minimax(game , possible_result , depth - 1 , evaluate))

    # it turns to who? player or bot? True -> player  False -> bot .
    if game.max_to_move(state) :

        # is player , return Maximum
        return max(all_possible_score)
    
    else :
        
        # is bot , return Minmum
        return min(all_possible_score)    
    



def minimax_decision(game: Game[S, A], state: S, depth: int, evaluate: Evaluation[S]) -> tuple[float, A]:
    """The decision of the player to move in state (not terminal), looking depth >= 1 moves
    ahead: its minimax value, and an action that achieves it. If several actions do, the first
    one in the order of game.actions."""

    # get the all possible action from this state
    all_possible_action = game.actions(state)

    #to know it is who turn? player or bot?
    who_turn = game.max_to_move(state)

    # if it is player
    if who_turn :
        
        # initialize the best score as -infinity , since we want to choose the MAX>0
        best_score = -math.inf

        best_action = None

        for action in all_possible_action :
            
            do_this_action = game.result(state , action)

            score = minimax(game , do_this_action , depth - 1 , evaluate)
            
            if score > best_score :

                best_score = score

                best_action = action

    else :
        
        # initialize the best score as infinity , since the MIN is < infinity
        best_score = math.inf

        best_action = None
        
        for action in all_possible_action : 

            do_this_action = game.result(state , action)

            score = minimax(game , do_this_action , depth - 1  , evaluate)

            if score < best_score :

                best_score = score

                best_action = action

    
    return (best_score , best_action)

            


# ------------------------------------------------------------------ alpha-beta

def ordered_children(game: Game[S, A], state: S, evaluate: Evaluation[S]) -> list[tuple[A, S]]:
    """The actions of the player to move in state, each with the state it leads to, best first
    for that player according to leaf_value: by decreasing value if MAX is to move, by
    increasing value if MIN is. Actions of equal value stay in the order of game.actions."""
    
    # to get the all possible actions in the current state
    all_possible_actions = game.actions(state)

    # create a tuple list ,  to store (action , state)
    all_possible_actions_with_state = []


    for action in all_possible_actions :

        do_this_action = game.result( state , action )

        all_possible_actions_with_state.append( (action , do_this_action) )


    # it is turn to who?

    if game.max_to_move(state) :

        return sorted(all_possible_actions_with_state , key = lambda x : leaf_value(game , x[1] , evaluate) ,  reverse = True)


    else :

        return sorted(all_possible_actions_with_state , key = lambda x : leaf_value(game , x[1] , evaluate ) ,  reverse = False)



def alphabeta(game: Game[S, A], state: S, depth: int, evaluate: Evaluation[S],
              alpha: float, beta: float, ordered: bool = False) -> float:
    """The minimax value of state, looking depth moves ahead, with alpha-beta pruning: alpha is
    the best value MAX is already sure to get on the path to state, and beta the best value for
    MIN. As in the lecture, MAX stops searching the remaining actions as soon as it finds a
    value >= beta, and MIN as soon as it finds a value <= alpha; the value returned is then not
    exact, but it does not change the decision above.

    Without ordering, generate the children one at a time, in the order of game.actions, so that
    pruning saves generating the remaining ones. With ordering, search them in the order of
    ordered_children, but only where depth >= 2: where depth is 1 the children are leaves, and
    sorting them would cost evaluating them all, which is what pruning saves."""
    
    # if game is over or depth = 0
    if game.is_terminal(state) or depth == 0 :

        return leaf_value(game, state , evaluate)

    if ordered == False or depth == 1 :
        

        # if game is not over

        #it turns to who?

        who_turn = game.max_to_move(state)

    
        # if it turns to player (MAX)
        if who_turn :
            
            # the best score , it will update when the code runing
            best_score = -math.inf

            all_possible_action = game.actions(state)

            for action in all_possible_action :
                
                do_this_action = game.result(state , action)

                score = alphabeta(game , do_this_action , depth - 1 , evaluate , alpha , beta , ordered)
                if score > best_score : 

                    best_score = score

                if best_score > alpha :

                    alpha = best_score

                if alpha >= beta :

                    break


        # if it turns to bot (MIN)  
        else :

            best_score = math.inf

            all_possible_action = game.actions(state)

            for action in all_possible_action :

                do_this_action = game.result(state , action)

                score = alphabeta(game , do_this_action , depth - 1 , evaluate , alpha , beta , ordered)
                if score < best_score :

                    best_score = score

                if best_score < beta :

                    beta = best_score

                if beta <= alpha :

                    break

        return best_score


    if ordered and depth >= 2 :

       # if game is not over
       
        #it turns to who?

        who_turn = game.max_to_move(state)

    
        # if it turns to player (MAX)
        if who_turn :

            # the best score , it will update when the code runing
            best_score = -math.inf

            for action , next_state  in ordered_children(game , state , evaluate) :

                score = alphabeta(game , next_state , depth - 1 , evaluate , alpha , beta , ordered)
                if score > best_score : 

                    best_score = score

                if best_score > alpha :

                    alpha = best_score

                if alpha >= beta :

                    break
    


        # if it turns to bot (MIN)  
        else :
            best_score = math.inf

            for action , next_state in ordered_children(game , state , evaluate) :

                score = alphabeta(game , next_state , depth - 1 , evaluate , alpha , beta , ordered)
                if score < best_score :

                    best_score = score

                if best_score < beta :

                    beta = best_score

                if beta <= alpha :

                    break
            
        return best_score
            

        

def alphabeta_decision(game: Game[S, A], state: S, depth: int, evaluate: Evaluation[S],
                       ordered: bool = False) -> tuple[float, A]:
    """The decision of the player to move in state (not terminal), looking depth >= 1 moves
    ahead, with alpha-beta pruning: the same value as minimax_decision and, without ordering,
    the same action. With ordering (and depth >= 2), the actions are searched in the order of
    ordered_children, and of equal values, the first one searched is chosen."""
    
    # initialize alpha and beta
    alpha = -math.inf

    beta = math.inf

    all_possible_action = game.actions(state)

    best_action = None


    if ordered == False or depth == 1 :

        who_turn = game.max_to_move(state)

        best_score = -math.inf

        if who_turn :

            for action in all_possible_action :

                do_this_action = game.result(state , action)

                score = alphabeta(game , do_this_action , depth - 1 , evaluate , alpha , beta , ordered)

                if score > best_score :

                    best_score = score

                    best_action = action

                    alpha = best_score


        else :

            best_score = math.inf

            for action in all_possible_action :

                do_this_action = game.result(state , action)

                score = alphabeta(game , do_this_action , depth - 1 , evaluate , alpha , beta , ordered)

                if score < best_score :

                    best_score = score

                    best_action = action

                    beta = best_score


        return (best_score , best_action)

    if ordered and depth >= 2 :

        if game.max_to_move(state) :

            best_score = -math.inf

            for action , next_state in ordered_children(game , state , evaluate) :

                score = alphabeta(game  , next_state , depth - 1 , evaluate , alpha , beta , ordered)

                if score > best_score :

                    best_score = score

                    best_action = action

                    alpha = best_score

        else :

            best_score = math.inf

            for action , next_state in ordered_children(game , state , evaluate) :

                score = alphabeta(game , next_state , depth - 1 , evaluate , alpha , beta , ordered)

                if score < best_score :

                    best_score = score

                    best_action = action

                    beta = best_score

        return (best_score , best_action)     
