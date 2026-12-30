"""Your answers. They are checked by a program: keep the names, and replace every None.

- Numbers: write them as numbers, for example 12 or 0.345. A percentage of 73.6% is 73.6.
- Settings: copy one line of TREES or NETWORKS, for example {"max_depth": 5}.
- Choices: write the letter, for example "a". Only one of the options is right.

"The first pair" and "the second pair" are your team's two pairs of kinds, in the order in which the
experiments print them. Your numbers depend on your team number: those of another team are wrong for you.
"""
from typing import Any

TEAM: int | None = None   # TODO
# One text for each member, for example ["Ada Lovelace, 999001234", "Alan Turing, 999005678"]
MEMBERS: list[str] | None = None   # TODO
# Which AI tools did you use, and for what? If you did not use any, say so.
AI_TOOLS: str | None = None   # TODO


# ---------------------------------------------------------------- Exercise 1: the perceptron (eta = 1)

# How many epochs did the perceptron need for the first pair?
FIRST_PAIR_EPOCHS: int | None = None   # TODO

# The second pair: how many of the 400 new images did the trained perceptron get wrong? (Compute it
# from the accuracy.)
SECOND_PAIR_WRONG: int | None = None   # TODO

# With eta = 0.01, the mistakes are exactly the same as with eta = 1. Why?
#   a. It is a coincidence: with other images, they would be different.
#   b. The learning rate matters only after the first 50 epochs.
#   c. All the weights and the bias are multiplied by 0.01, and that never changes the sign of the sum.
#   d. The learning rate multiplies only the bias, and the bias is not used in the output.
SAME_MISTAKES: str | None = None   # TODO

# The second pair: suppose that you train for thousands of epochs more, and that the mistakes on the
# 600 images fall almost to 0. What can you say about the accuracy on new images?
#   a. It will be almost 100% too.
#   b. Nothing sure: the perceptron may be memorizing the 600 images. We have to measure it.
#   c. It will be the same as after 50 epochs, because the images are the same.
#   d. It will be 50%, because the two kinds look alike.
MORE_EPOCHS: str | None = None   # TODO


# ---------------------------------------------------------------- Exercise 2: the first question of a tree

# The second pair, with its best question. From the counts that the experiment prints, compute by hand
# the Gini impurity of its "yes" group and of its "no" group, with three decimals.
IMPURITY_YES: float | None = None   # TODO
IMPURITY_NO: float | None = None   # TODO

# Suppose that the tree stops after this question, and that each group answers its most common kind. How
# many of the 600 images does it get wrong?
ONE_QUESTION_WRONG: int | None = None   # TODO

# The best score of your first pair is lower than that of your second pair. Why?
#   a. The first pair has fewer images.
#   b. The impurity before any question is lower for the first pair.
#   c. The threshold of the first pair's question is lower.
#   d. For the first pair, one pixel is mostly dark in one kind and bright in the other: the groups are purer.
LOWER_SCORE: str | None = None   # TODO


# ---------------------------------------------------------------- Exercise 3: decision trees

# Which of the trees in your list TREES overfits the most: the largest difference between its accuracy
# on the training set and on the validation set?
MOST_OVERFIT_TREE: dict[str, Any] | None = None   # TODO

# A tree with max_depth = 2: how many different kinds of clothes can it answer, at most?
KINDS_WITH_DEPTH_2: int | None = None   # TODO

# What happens to the two accuracies as the tree grows deeper?
#   a. Both keep rising, up to 100%.
#   b. The one on the training set keeps rising; the one on the validation set rises, and then stops or falls a little.
#   c. Both rise at first, and then both fall.
#   d. The one on the training set falls; the one on the validation set keeps rising.
DEEPER_TREES: str | None = None   # TODO


# ---------------------------------------------------------------- Exercise 4: neural networks

# How many weights and biases, in all, does your BEST_NETWORK have? Compute it by hand: 196 inputs, your
# hidden layers, 10 outputs, and one bias for each hidden and output neuron.
NETWORK_WEIGHTS: int | None = None   # TODO

# Which of the networks in your list NETWORKS overfits the most?
MOST_OVERFIT_NETWORK: dict[str, Any] | None = None   # TODO

# What goes wrong with a learning rate that is far too small, such as 0.0001 for 50 epochs?
#   a. The network memorizes the training images.
#   b. The weights jump from one side of the good values to the other.
#   c. Some of the neurons are removed.
#   d. The steps are so short that the network is still learning when the epochs run out.
TOO_SMALL: str | None = None   # TODO

# And with one that is far too large, such as 1?
#   a. The steps are so long that they jump past the good values: it learns badly, or nothing.
#   b. The network learns perfectly, only faster.
#   c. The training accuracy reaches 100%, and the validation accuracy falls.
#   d. The network needs many more epochs, but in the end it is just as good.
TOO_LARGE: str | None = None   # TODO


# ---------------------------------------------------------------- Exercise 5: your decision

# The accuracy of your BEST_TREE and your BEST_NETWORK on the test set, in percent:
TREE_TEST: float | None = None   # TODO
NETWORK_TEST: float | None = None   # TODO

# Which kind of clothes is the hardest for your network (the smallest share right), and which kind does
# it most often take it for? Write them as the experiment does, for example "ankle boot".
HARDEST_KIND: str | None = None   # TODO
TAKEN_FOR: str | None = None   # TODO

# Why do we measure the two chosen models on a third set of images, and not trust the validation accuracy?
#   a. The test images are easier.
#   b. The validation set was used to compute the weights.
#   c. We chose them because they did well on the validation set: part of that may be luck.
#   d. A model learns a little more each time that it is measured.
WHY_A_TEST_SET: str | None = None   # TODO

# What does a small tree have in its favour, compared with a network?
#   a. It combines many pixels in each question.
#   b. Every answer can be traced to a short list of questions.
#   c. It is more accurate on images.
#   d. It cannot overfit, whatever its depth.
IN_FAVOUR_OF_TREES: str | None = None   # TODO
