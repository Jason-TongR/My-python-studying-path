# Lab: language models, from counting to a space of words

In part 1 you build k-gram models by counting, and they write sentences in the style of Wikipedia. In part 2 you train
a small neural network on the same text with scikit-learn, and look at what its hidden layer has learned. In part 3 you
do arithmetic with word vectors: what is *Chinese - China + Italy*? And *dumplings - China + Korea*?

You need Python 3.10 or later and scikit-learn, as in the last labs (`python -m pip install scikit-learn`; NumPy comes
with it). Run the commands in this folder:

```
python check.py                                    check the functions you have written

python main.py after the united                    part 1: what comes after "the united"?
python main.py write                               part 1: sentences with several k (also: write 3 the city)
python main.py unseen                              part 1: how much of 1,000 new sentences was never seen

python main.py network                             part 2: train the network and compare it with counting
python main.py like two he                         part 2: the closest words in the hidden layer
python main.py compare he                          part 2: what comes next, by counting and by the network

python main.py near dumplings shantou              part 3: the closest words
python main.py words chinese - china + italy       part 3: arithmetic with words
python main.py raw dumplings - china + korea       part 3: the same, without leaving out the words of the question
python main.py quiz                                part 3: all the analogies in vectors.py (also: quiz mine)
python main.py map                                 if you have time: a map of words
```

| File | What it contains | What you do |
|---|---|---|
| `kgrams.py` | k-gram models | write `train`, `probability`, `next_word` |
| `network.py` | a neural model | write `one_hot`, `examples`, `make_network`, `word_vector` |
| `vectors.py` | arithmetic with words, and the list of analogies | write `similarity`, `analogy`, `closest`; add analogies |
| `main.py`, `data.py`, `check.py` | the experiments, the data, the tests | run them |

**Python for Java programmers.** `words[i:j]` is the part of a list from position `i` to `j - 1`, and `tuple(...)` turns
it into a tuple: a list that cannot change, so that it can be a key of a map. `counts` is a map from a context to a
`Counter`, a map from a word to a number that starts at 0: `counts[context]["cat"] += 1` just works. `sum(c.values())`
adds all the numbers of the counter `c`. `list(c)` and `list(c.values())` give its keys and its numbers, in the same
order. `for a, b in zip(xs, ys)` goes through two lists together.

## Part 1: writing by counting (about 15 minutes)

The text is 39,000 sentences of Wikipedia: almost 900,000 words, all in lower case. Punctuation marks count as words.

1. **In code.** Write `train`, `probability` and `next_word` in `kgrams.py`, and test them with `python check.py`.
2. **What comes next?** Run `python main.py after the`, then `after the united`, and then with words of your choice.
   - What happens to the number of examples as the context gets longer? And to the number of different next words?
3. **A machine writer.** Run `python main.py write` a few times.
   - How do the sentences change from k = 1 to k = 5?
   - Look at the longest piece copied from the text. With k = 5 the sentences are very good. How many did the model
     invent? What is this called in machine learning?
   - With k = 3, find a place where the sentence changes its subject. Why does the model not notice?
4. **New sentences.** Run `python main.py unseen`.
   - With k = 2, about 29% of the pairs of words are new, but 98% of the new sentences get probability 0. How can both
     be true?

## Part 2: a neural model (about 20 minutes)

The network sees one word, and gives a probability to each possible next one. To make it fast, it knows only the 400
most frequent words: 400 inputs (a one-hot vector), 24 hidden units, 400 outputs. scikit-learn adds the softmax by itself.

5. **In code.** Write the four functions in `network.py`, and test them. `word_vector` is one line, but think about it:
   what is a one-hot vector times a matrix?
6. **Train it.** Run `python main.py network`: 227,000 examples, from ten seconds to a minute.
   - What does counting say about a pair of words that it has never seen? And the network?
7. **The hidden layer.** Write `similarity` and `closest` in `vectors.py` (see part 3). Then run `python main.py like`,
   and `python main.py like` with words of your choice.
   - Which are the neighbours of *two*, *he*, *north* and *august*? Nobody explained to the network what a number or a
     month is. How could it find out?
   - Look at *may*. Why does it have two kinds of neighbours?
   - Find a word whose neighbours are strange. Why could that be?
8. **Compare.** Run `python main.py compare he`, and with other words. When do the two models agree, and when not?

## Part 3: arithmetic with words (about 25 minutes)

Our network read 900,000 words. The vectors of this part (GloVe) were learned from six billion words of Wikipedia and
newspapers, with the same idea: words that appear in the same company get similar vectors. There are about 21,000 words,
with 100 numbers each.

9. **In code.** Finish `vectors.py`: `similarity`, `analogy` and `closest`.
10. **Neighbours.** Try `python main.py near` with foods, cities, sports, and members of the family.
    - Try `near apple`. Is it the fruit? Why?
11. **Peoples and foods.** Run `python main.py words chinese - china + italy`.
    - Say in words what *chinese - china* means. Then try it with other countries, and with foods and drinks:
      `dumplings - china + italy`, `vodka - russia + mexico`.
    - Run `python main.py raw dumplings - china + korea`. Which word is really the closest? Why do we leave out the words
      of the question? Is that a fair way to present the result?
12. **The quiz.** Run `python main.py quiz`. It tries 36 analogies, and shows the five closest words for each.
    - Which ones fail? Is the answer of the machine always worse than ours?
    - *teacher - school + hospital* gives *nurse* before *doctor*. And what about `doctor - man + woman`? These vectors
      learned from what people write: what else could they have learned from it?
13. **Yours.** Add at least five analogies to `"mine"` in `vectors.py`, and run `python main.py quiz mine`. Try to find a
    beautiful one that works, and one that should work and does not. Ideas:
    - provinces and their capitals; rivers; your home town;
    - food and drink of different countries; music, sports and clothes: *erhu*, *wushu*, *kimono*, *flamenco*;
    - companies, currencies, religions; plurals, verbs in the past, *big* and *bigger*;
    - sums, without a minus sign: `python main.py words river + china`, `words wine + sparkling`.

**To finish:** each pair writes its best analogy on the board. The class votes.

## If you have time

- **A map.** `python main.py map` draws some words in two dimensions. Open `map.html`, and then change `GROUPS` in
  `main.py` to draw your own words.
- **The network.** At the top of `main.py`, change `UNITS` (2? 100?), `EPOCHS`, or `SIZE`, the number of words (800
  takes two or three times as long), and train again. What happens to the neighbours?
- **A better context.** Our network sees one word. What would you change so that it sees two?
