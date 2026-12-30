# Lab: decision trees, from questions to case studies

A decision tree is a set of nested questions. In part 1 you score questions yourself, with the
Gini impurity, on the 891 passengers of the Titanic, as in the lecture. You try questions of
different kinds, write your own, and grow a whole tree with your code. In part 2 scikit-learn
grows the tree: you compare it with yours, and see what happens when a tree grows too deep. In
part 3 you design new inputs, which let a tree ask better questions. In part 4 you take trees to
last week's tumours, and compare them with a network.

You need Python 3.10 or later. Part 1 needs nothing else. Parts 2 to 4 need scikit-learn, as last
week. If you don't have it yet, install it now, while you work on part 1:

```
python -m pip install scikit-learn
```

Run the commands in this folder (on some systems, type `python3` instead of `python`):

```
python check.py                  check the functions you have written

python main.py questions         part 1: how good each question is, for all the passengers
python main.py questions men     part 1: the same for the men only (also: women)
python main.py grow              part 1: a tree of depth 3, grown with your functions (also: grow 2 mine)

python main.py tree              part 2: scikit-learn's tree of depth 3 (also: tree 5, tree none)
python main.py depths            part 2: trees of every depth, tested on new passengers

python main.py diagonal          part 3: a slanted border, without and with a new input (also: diagonal 2)
python main.py designed          part 3: the Titanic with your new inputs (also: designed 3)

python main.py tumours           part 4: trees and networks on last week's tumours

python main.py round             if you have time: a round region
python main.py digits            if you have time: a tree reads handwritten digits
```

| File | What it contains | What you do |
|---|---|---|
| `titanic.csv` | the 891 passengers of the classic Kaggle training set | |
| `data.py` | reads the passengers; makes the tables for scikit-learn; the other data | read its top |
| `questions.py` | questions about passengers, how good each one is, and how a tree grows | write `gini`, `split`, `score` and `best`; add questions to `MY_QUESTIONS` |
| `learn.py` | trees from scikit-learn | write `make_tree` and `cross_val` |
| `design.py` | new inputs, computed from the others | write `with_difference` and `designed_inputs` |
| `main.py` | the experiments; their settings are at the top | run it |
| `check.py` | tests for the functions you write | run it |

**Python for Java programmers.** A passenger `p` has attributes, as a Java object has fields:
`p.sex`, `p.age`, `p.ticket_class`. `None` is Python's `null`: `p.age` is `None` when the age is
unknown, so check `p.age is not None` before you compare it with a number. A question is a pair
(a tuple) of a text and a function: `("sex is female", lambda p: p.sex == "female")`, where
`lambda p: ...` is Java's `p -> ...`. Unpack the pair with `text, test = question`, and call the
function with `test(p)`. `[p for p in passengers if test(p)]` builds the list of the passengers
for whom the test is true, and `[p.survived for p in group]` the list of their labels.
`labels.count(1)` counts the 1s in a list, `set(labels)` gives its different values, `len(xs)`
the length of a list, and `x ** 2` is x squared.

## Part 1: questions, by hand (about 20 minutes)

From the lecture: the Gini impurity of a group is G = 1 − (p₁² + … + pₖ²), where pᵢ is the share
of class i in the group. A question splits a group in two, "yes" and "no". Its score is the G of
the two groups, averaged with weights given by their sizes: the lower, the better. A tree asks
the best question, then does the same again inside each of the two groups.

1. **In code.** Write `gini`, `split`, `score` and `best` in `questions.py`, and test them with
   `python check.py`. Part 1's tests should all be OK.
2. **The first question.** Run `python main.py questions`. The list `QUESTIONS` in
   `questions.py` holds questions of five kinds: about a category, about a category with an
   order, about a number against a threshold, about a number that can be unknown, and about two
   inputs at once. The table adds, for each number column, the best of all its thresholds.
   - Which is the best first question for the tree? Is it a surprise?
   - "ticket class is 1st or 2nd" and "ticket_class <= 2.5" have the same score. Why? Could a
     single threshold ask "ticket class is 2nd"?
   - 177 passengers have no recorded age. In "age is known and at most 10", which group do they
     join? Is that a choice you would always make?
3. **A better question.** Write questions of your own in `MY_QUESTIONS`, at the end of
   `questions.py`, and run `python main.py questions` again. Can you beat "sex is female" (0.333)?
   Hint: the rule at sea was "women and children first". Then run `python main.py grow 2 mine`,
   which lets the tree use your questions too.
   - Your best question probably uses two inputs. The tree asks about one input at a time: how
     could it still get the same effect, and at what cost?
4. **The next questions.** Run `python main.py questions men` and `python main.py questions women`
   to find the best second questions. Then `python main.py grow` grows a whole tree of depth 3
   with your functions; at the top it tries 352 questions.
   - Compare it with the lecture's Titanic tree.
   - Among the women in 1st and 2nd class, the tree asks "age <= 2.5". How many passengers does
     that question set apart? Is it worth asking?
   - Both leaves under "ticket_class <= 1.5" say DIED. Why does the tree ask that question at all?

## Part 2: a library grows the tree (about 15 minutes)

`learn.py` describes the calls you need. As in the lecture, scikit-learn sees each passenger as 9
numbers (`INPUTS` in `data.py`): the sex becomes "female", 1 or 0, the port becomes three
columns, and an unknown age becomes NaN, "not a number".

5. **In code.** Write `make_tree` and `cross_val` in `learn.py`, and test them with
   `python check.py`. The last test of part 2 checks that you get the lecture's 81.6%.
6. **scikit-learn's tree.** Run `python main.py tree`.
   - Is it the same tree as yours? What does "female <= 0.5" ask, and which branch is which?
   - scikit-learn only asks "number <= threshold". How does it ask "boarded at Cherbourg"? Why is
     the port three columns of 1 or 0, and not one column with S = 0, C = 1 and Q = 2?
   - The tree is right on 82.7% of the passengers it was grown from, and on 81.6% of new
     passengers. Which number tells you how good it is?
7. **Depth.** Run `python main.py depths`, then `python main.py tree none`.
   - Which depth does best on new passengers? What happens to the two accuracies as the tree grows
     deeper, and why?
   - In the tree with no limit, find a leaf that holds a single passenger. What has the tree
     learned there?

## Part 3: designing better questions (about 15 minutes)

A tree asks about one input at a time. Give it a new input, computed from the others, and it can
ask a question it could not ask before.

8. **A slanted border.** Points in a square are in class 1 when they lie above the diagonal,
   y > x. Write `with_difference` in `design.py`, which adds the input y − x, and run
   `python main.py diagonal`. The pictures show the tree's answer all over the square.
   - Why does the tree on x and y draw a staircase? How many leaves does it use? (Also try
     `diagonal 2` and `diagonal none`.)
   - With y − x, how many questions does the tree need, and which?
   - What did we need to know to design that input?
9. **New inputs for the Titanic.** Write `designed_inputs` in `design.py`: for each passenger,
   the number of relatives aboard, and 1 or 0 for "woman or child". Run `python main.py designed`.
   - At which depths do the new inputs help on new passengers? Read the tree of depth 2: what
     rule does it state?
   - Run `python main.py designed 3`. Among the women and children in 3rd class, which question
     took the place of the lecture's "fare <= 23.35"? Why could the fare stand in for it?
   - Add an input of your own to `DESIGNED` and to `designed_inputs`, for instance "travelling
     alone" or "fare per person", and test it.

## Part 4: case study, last week's tumours (about 10 minutes)

10. Run `python main.py tumours`. It uses last week's split of the 569 tumours. On its 171 test
    tumours, last week's network with two inputs was right on 90.6%, with a precision of 94% and a
    recall of 80% for malignant tumours.
    - With the same two inputs, how do the small trees compare with that network?
    - With all 30 measurements, which model is the most accurate? Which misses the fewest
      malignant tumours? (With only 171 test tumours, a difference of two or three could be luck.)
    - Read the tree of depth 3. Which measurements does it ask about? Could a doctor follow it?
    - Which model would you use in a hospital, and why? On the Titanic, a small tree did as well
      as a network: why not here?

## If you have time

- **A round region.** `python main.py round` shows points that are in class 1 inside a circle.
  Write `with_distance` in `design.py`, and run it again. How many questions does the tree need
  now?
- **A tree reads digits.** `python main.py digits` grows a tree on last week's handwritten digits.
  What are its questions about? How does it compare with last week's network? Is this tree
  readable, in the sense of the lecture?
- **Other settings.** At the top of `main.py`, set `MIN_LEAF = 10` (no leaf may hold fewer than
  10 passengers) and run `python main.py depths` again. What changes for the deep trees, and why?
  Then set `MIN_LEAF` back to 1, set `CRITERION = "entropy"`, and run `python main.py tree`. Is it
  the same tree?
