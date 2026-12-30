# Introduction to Artificial Intelligence · Assignment 3

**Machine learning: teaching a computer to recognize clothes**

| | |
|---|---|
| **Teams** | 3 to 5 students |
| **Submission** | Thursday, January 7, 2027, 23:59, on Moodle |
| **Covers** | lectures 8 and 9, and their labs: the perceptron, neural networks, decision trees, overfitting |
| **Workload** | about one week of part-time work for a team |

[Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) is a public collection of images
of ten kinds of clothes, from T-shirts to ankle boots. It was made as a harder replacement for the
handwritten digits. Here each image has 14 × 14 pixels: 196 numbers, from 0 (black) to 1 (white).

First you write two small pieces yourselves, in plain Python: a perceptron, and the way a decision
tree chooses its first question. Then you use scikit-learn's trees and networks on all ten kinds,
try different settings, measure their accuracy, and decide which ones work best.

## Getting started

You need Python 3.10 or later and scikit-learn, as in the labs: `python -m pip install scikit-learn`.
The images are in the folder `data/`: there is nothing to download.

```
python -m unittest                               run the tests (in this folder)
python experiments.py --team 7                   run the experiments for team 7
python experiments.py --team 7 --part trees      only one part: perceptron, gini, trees, networks
python experiments.py --team 7 --part final      your best tree and network on the test set (at the end)
```

Your **team number** is given on Moodle. Your experiments use images chosen from it, so every team
has its own results.

| File | What it contains | What you do |
|---|---|---|
| `perceptron.py` | the perceptron | exercise 1 |
| `gini.py` | how a tree chooses a question | exercise 2 |
| `models.py` | trees and networks from scikit-learn, and the settings to try | exercises 3, 4 and 5 |
| `clothes.py`, `experiments.py`, `test_assignment.py` | your team's images, the experiments, the tests | run them; do not change them |
| `answers.py` | the questions of the five exercises | write your answers |

Every place where you must write something says `TODO`. Keep the names and the parameters of the
functions: the tests, the experiments and the grading use them. In exercises 1 and 2, use only plain
Python: no NumPy, no scikit-learn, nor any other library that has to be installed.

## Exercise 1: a perceptron, by hand (20 points)

Write `predict` and `train` in `perceptron.py`, as in the lab. The experiment uses your perceptron to
tell two kinds of clothes apart, for two pairs of kinds: an easy one and a hard one.

- **Points.** `predict` 4, `train` 8, and four answers of 2 points each: how many epochs your first pair
  needed, how many new images of your second pair are wrong, what the learning rate changes here, and
  what more epochs would do.

## Exercise 2: the first question of a tree, by hand (20 points)

Write `gini`, `score` and `best_threshold` in `gini.py`. The experiment uses them to find the best
question about each pixel, and the best of all, for the same two pairs.

- **Points.** `gini` 4, `score` 4, `best_threshold` 4, and four answers of 2 points each, about your second
  pair: the impurity of its two groups, by hand; the mistakes of a tree with this single question; and
  why the best score of the first pair is lower.

## Exercise 3: decision trees (20 points)

Write `make_tree` and `try_model` in `models.py`. Then add settings to the list `TREES`: **at least 8
different trees** in all, with at least 4 values of `max_depth` and 2 of `min_samples_leaf`. The experiment
trains each tree, and prints its accuracy on the training set and on the validation set, images that it
has never seen.

| Setting | Meaning |
|---|---|
| `max_depth` | the largest number of questions on any path (`None`: no limit) |
| `min_samples_leaf` | the fewest training images that a leaf may hold |
| `criterion` | how questions are scored: `"gini"` or `"entropy"` |

- **Points.** `make_tree` 2, `try_model` 3; your list 7 (8 trees 3, the values of `max_depth` 2, those of
  `min_samples_leaf` 2); and three answers: which of your trees overfits the most (3), how many kinds a
  tree of depth 2 can tell apart (2), and what happens as trees grow deeper (3).

## Exercise 4: neural networks (20 points)

Write `make_network` in `models.py`. Then add settings to the list `NETWORKS`: **at least 8 different
networks** in all, with at least 3 values of `hidden_layer_sizes` and 3 of `learning_rate_init`.

| Setting | Meaning |
|---|---|
| `hidden_layer_sizes` | the hidden layers: `(32,)` is one layer of 32 neurons, `(64, 32)` two layers |
| `learning_rate_init` | the learning rate, η |
| `max_iter` | the largest number of epochs |
| `alpha` | how strongly large weights are discouraged: a remedy against overfitting |

Change **one setting at a time**, to see what it does, before you combine the good ones. Networks with
up to a few hundred neurons train in seconds; one that needs more than two minutes is not counted.

- **Points.** `make_network` 3; your list 7 (8 networks 3, the values of `hidden_layer_sizes` 2, those of
  `learning_rate_init` 2); and four answers: how many weights your best network has (3), which of your
  networks overfits the most (3), and what goes wrong when the learning rate is too small (2) or too
  large (2).

## Exercise 5: your decision (20 points)

Write your choices in `BEST_TREE` and `BEST_NETWORK`, at the end of `models.py`: one tree and one network
of your lists, chosen by their accuracy on the **validation** set. Only then, run `--part final`: it
measures them on the test set, images that played no part in your choice. Do not change your choice
afterwards: a disappointing result on the test set does not lower your grade.

- **Points.** Your two choices, 3 each: each must be at the top of your own list on the validation set, or
  very close to it. Then the answers: the accuracy of the two on the test set (2 each), the kind of
  clothes that your network finds the hardest (3) and what it takes it for (2), why we need a test set
  (2), and what a small tree has in its favour (3).

## Grading

**The assignment is graded by a program**, out of 100 points, so the names and the form of your answers
matter:

- **Your functions** are tested with other examples than those of `test_assignment.py`. The tests that you
  have check part of your work: passing them is necessary, not sufficient.
- **Your settings** are trained again on your team's images, and your answers are compared with the results.
  Small differences between computers, or versions of scikit-learn, are normal and are allowed for.
- **Your answers** are read from `answers.py`. An answer that is missing gets no points. The answers depend
  on your team number and on your own lists of settings.

Before you submit, run `python -m unittest` one last time: it also checks that no answer is missing, and
that each one has the right form (not that it is right).

## Submission

One member of the team uploads a single file, `team-N.zip` (N being your team number, as in `team-7.zip`), on Moodle
before **Thursday, January 7, 2027, 23:59**. It contains this whole folder, with your code and your
completed `answers.py`. Do not rename the files. Late submissions are not accepted, unless agreed in advance.

## Use of AI tools

The purpose of the assignment is that you learn how these models work. You may use AI assistants the
way you would use a textbook or a teaching assistant: to understand a concept, an error message or a
Python feature. You may not submit code or answers that you could not have written and explained
yourselves. In `answers.py`, declare which tools you used and for what. Every member of the team is
responsible for the whole submission.

Teams may discuss ideas, but each team writes its own code and answers.
