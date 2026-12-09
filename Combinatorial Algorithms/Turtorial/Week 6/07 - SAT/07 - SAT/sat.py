# The SAT Problem
#
# This file is part of the Winter 2026 edition of the Combinatorial Algorithms
# course taught at the Guangdong Technion Israel Institute of Technology, Shantou, China
#
# copyright (C) 2026 Valentin Cassano
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

from typing import Literal

type Prop = int # Propositional variable p (a positive integer)

type Not  = tuple[Literal['N'], Form]
type And  = tuple[Literal['K'], Form, Form]
type Or   = tuple[Literal['A'], Form, Form]

type Form = Prop | Not | tuple[Literal['A', 'K'], Form, Form]

type Lit  = int       # a literal (positive or negative proposition symbol)

type NNF = Lit | tuple[Literal['A', 'K'], NNF, NNF]
type DNF = list[list[Lit]] # list of terms
type CNF = list[list[Lit]] # list of clauses


def parse(phi:str) -> Form:
    """
    the parse tree for phi
    """
    # require: phi is a formula in Polish notation
    # ensure:  parse(phi) is the parse tree for phi

    stack = []
    
    for symbol in reversed(phi):

        if symbol == 'N':

            stack.append(('N', stack.pop()))

        elif symbol in {'K', 'A'}:

            stack.append((symbol, stack.pop(), stack.pop()))

        else: # symbol in props

            stack.append(int(symbol))

    return stack[0]

def read(phi:str) -> list[list[Lit]]:
    """
    build a formula in DNF | CNF from a string
    """
    # require: phi is properly formatted
    # ensure:  psi is the formula representation of phi
    psi:list[list[Lit]] = []

    return psi

def eval(phi:Form, v:set) -> int:
    """
    the truth value of phi under an assignment v
    """
    # require: phi is the parse tree of a formula
    #          phi has proposition symbols in [0:n)
    #          v in 2^n
    # ensure:  eval(phi, v) = M_v(phi)

    match phi:

        case ('N', _): # Not

            result = 1 - eval(phi[1], v)

        case ('K', _, _): # And

            result = min(eval(phi[1], v), eval(phi[2], v))

        case ('A', _, _): # Or

            result = max(eval(phi[1], v), eval(phi[2], v))

        case _: # Prop

            sign   = 1 if phi >= 0 else -1   # -1 if phi = not psi else 1
            result = (sign * phi) in v

            if sign == -1: result = 1-result
    
    return result

# def sat(phi:Form, n:int) -> bool:
#     """
#     is phi satisfiable?
#     """
#     # require: phi is the parse tree of a formula
#     # ensure: sat(phi) iff phi is satisfiable
    
#     result = any( eval(phi, unrank(i, n)) for i in range(2**n) )

#     return result

def nnf(phi:Form, bit:bool = True) -> NNF:
    """
    converts phi to its NNF
    """
    # require: phi is the parse tree of a formula
    # ensure:  nnf(phi) is the parse tree of the NNF of phi

    match phi:
    
        case ('N', _): # Not

            psi = nnf(phi[1], not bit)

        case (_, _, _): # And | Or

            psi = ('K' if (phi[0] == 'K') == bit else 'A', nnf(phi[1], bit), nnf(phi[2], bit))

        case _: # Prop

            sign = (-1)**(not bit) # encode negation as < 0
            psi  = sign * phi

    return psi

def dnf(phi:NNF) -> DNF:

    psi = []

    match phi:
        
        case ('A', _, _): # Or

            psi = dnf(phi[1]) + dnf(phi[2])

        case ('K', _, _): # And

            for s, t in dnf(phi[1]), dnf(phi[2]):
    
                psi += [s+t]

        case _: # Prop

            psi = [[phi]]

    return psi

def sat2(phi:DNF) -> bool:
    """
    is phi satisfiable?
    """
    # require: phi is in dnf
    # ensure:  sat2(phi) iff phi is satisfiable

    result = any( not any(-literal in term  for literal in term) for term in phi )

    return result

def simplify(phi:CNF, l:Lit) -> CNF:
    """
    sets the literal lit to true in the CNF
    """
    # require: true

    # to be completed in class

    return []
    # ensure: no clause contains lit, and -lit is removed from the other clauses

def dpll(phi:CNF) -> bool:
    """
    looks for a model of the CNF F by unit propagation and splitting
    """

    # to be completed in class

    return True
    # ensure: dpll(phi) iff phi is satisfiable
