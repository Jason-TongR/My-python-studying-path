# Lab: a perceptron by hand, then a library

In part 1 you write the perceptron's learning rule yourself, and use it to tell iris setosa
apart from the other two species, as in the lecture. Then you see why the same perceptron
cannot do it for versicolor. In part 2 you use scikit-learn, a machine-learning library, to train
a perceptron and a multi-layer network on all three species, and then on 1,797 handwritten
digits. You measure them with a test set, confusion matrices, precision and recall.

You need Python 3.10 or later. Part 1 needs nothing else. Part 2 needs scikit-learn; install it
now, while you work on part 1:

```
python -m pip install scikit-learn
```

Run the commands in this folder (on some systems, type `python3` instead of `python`):

```
python check.py                    check the functions you have written

python main.py hand                part 1: the paper exercise, step by step
python main.py setosa              part 1: setosa against the rest, with the four measurements
python main.py setosa petals       part 1: the same with the petals only, drawn as text (also: sepals)
python main.py versicolor petals   part 1: versicolor against the rest (also: virginica; all, petals or sepals)

python main.py iris                part 2: the three species, with scikit-learn
python main.py digits              part 2: the handwritten digits
python main.py mistakes            part 2: the digits that the network gets wrong, drawn as text
```

| File | What it contains | What you do |
|---|---|---|
| `iris.csv` | the 150 flowers, in the shuffled order used in the lecture | |
| `data.py` | reads the flowers; makes the examples "this species (1) or not (0)" | read it |
| `perceptron.py` | the perceptron | write `predict` and `train_epoch` |
| `learn.py` | the scikit-learn part | write `split`, `make_models`, `fit_and_score`, `confusion`, `precision_recall` |
| `main.py` | the experiments; their settings are at the top | run it |
| `check.py` | tests for the functions you write | run it |

**Python for Java programmers.** A list is `[1.0, 2.0]`, and `len(xs)` gives its length.
`zip(w, x)` pairs up two lists, so `for wi, xi in zip(w, x):` walks through both together.
`sum(wi * xi for wi, xi in zip(w, x))` is the weighted sum. `[wi + 1 for wi in w]` builds a new
list. A function can return several values, as in `return w, b, mistakes`, and the caller
unpacks them with `w, b, mistakes = train_epoch(...)`. Indentation marks the blocks, and there
are no braces.

## Part 1: one perceptron, by hand (about 30 minutes)

The rule from the lecture: the output is 1 if w₁x₁ + … + wₙxₙ + b > 0, and 0 otherwise. After
a mistake on an example (x, y), with error = y − output, the weights and bias change:

```
wᵢ ← wᵢ + η · error · xᵢ        b ← b + η · error
```

1. **On paper.** Setosa is 1 and the other species are 0. The inputs are the petal length and
   the petal width. Start with w = (0, 0), b = 0, η = 1, and go through the first six flowers of
   the file once, in this order:

   | flower | petal length | petal width | y | output | error | w after | b after |
   |---|---|---|---|---|---|---|---|
   | versicolor | 4.4 | 1.4 | 0 | | | | |
   | setosa | 1.9 | 0.4 | 1 | | | | |
   | setosa | 1.0 | 0.2 | 1 | | | | |
   | virginica | 5.1 | 1.5 | 0 | | | | |
   | setosa | 1.4 | 0.2 | 1 | | | | |
   | versicolor | 3.9 | 1.4 | 0 | | | | |

   Is the second flower right with the final weights? What would happen next?
2. **In code.** Write `predict` and `train_epoch` in `perceptron.py`, and test them with
   `python check.py`. Part 1's tests should all be OK. Then check your table with
   `python main.py hand`.
3. **Setosa.** Run `python main.py setosa`, then `python main.py setosa petals` and
   `python main.py setosa sepals`.
   - Why does learning stop? What does an epoch without mistakes tell you?
   - In the petals picture, many lines would separate the two groups. Why does the perceptron
     stop at this one, so close to the setosas?
   - With the sepals it takes 640 epochs, and 1,568 corrections. Look at the sepals picture: why
     is it so much harder?
4. **Versicolor and virginica.** Run `python main.py versicolor petals`, then
   `python main.py versicolor` and `python main.py virginica`.
   - Why does learning never stop for versicolor? Look at the picture: could any line do it?
   - Virginica gets down to 4 mistakes in its best epoch, but never 0. What does that tell
     you about virginica and the others?
5. **The learning rate.** Set `ETA = 0.1` at the top of `main.py` and run
   `python main.py setosa` again. Compare the mistakes and the weights with those for η = 1.
   Why is the learning exactly the same, only scaled? (Hint: what is every weight after the
   first correction, starting from 0?) Then set `ETA` back to 1.

## Part 2: a library, scikit-learn (about 30 minutes)

`learn.py` describes how every scikit-learn classifier is used: `fit`, `predict` and `score`.
The functions you need are already imported at its top. What each one does:

```python
train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)   # gives X_train, X_test, y_train, y_test
Perceptron(random_state=0)
MLPClassifier(hidden_layer_sizes=(32,), learning_rate_init=0.001, max_iter=2000, random_state=0)
model.fit(X_train, y_train)     model.score(X, y)     model.predict(X)
confusion_matrix(y_true, y_predicted)
```

6. **In code.** Write the five functions of `learn.py`, and test them with `python check.py`.
   `main.py` rescales every input to mean 0 and spread 1 before training, because networks
   learn better that way.
7. **The three species.** Run `python main.py iris`.
   - Look at the perceptron's confusion matrix. Which species does it get wrong, and why? Use
     what you saw in part 1. (The library's `Perceptron` trains one perceptron per species,
     each one "this species or not", and answers with the species whose weighted sum is
     largest.)
   - Why does the network do better? Why is each model's accuracy lower on the test set than
     on the training set?
8. **Handwritten digits.** Run `python main.py digits`. Each digit is an 8 × 8 image, so it
   has 64 inputs, one per pixel, with ink from 0 to 16.
   - Which digits does the perceptron confuse most often? Find them in its confusion matrix.
   - For the perceptron, digit 1 has a precision of 85% and a recall of 96%. Explain both
     numbers in words: what kind of mistake does each one count?
   - Run `python main.py mistakes`. Would you have recognized those digits?

## If you have time

- **The size of the network.** Set `HIDDEN` at the top of `main.py` to `(2,)`, then `(8,)`,
  `(128,)` and `(64, 32)`, and run `python main.py digits` each time. What happens with only 2
  hidden units, and why?
- **Less data.** Set `HIDDEN` back to `(32,)` and `TRAIN_SIZE = 50`, then 200: the models train
  on only that many digits. Compare the accuracies on the training set and on the test set.
  What is going on? (Lecture: test on examples it has never seen.)
- **A model without learning.** Add a third model to `make_models`:
  `"neighbours": KNeighborsClassifier(3)`, with
  `from sklearn.neighbors import KNeighborsClassifier` at the top of `learn.py`. It answers
  with the most common class among the 3 training digits closest to the new one. How does it
  compare? What does it have to keep in memory, and what does it compute for every new digit?
