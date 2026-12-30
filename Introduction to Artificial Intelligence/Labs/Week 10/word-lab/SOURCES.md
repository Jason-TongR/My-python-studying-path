# Where the data comes from

- `wikipedia.txt`, `new-sentences.txt`: sentences of Wikipedia articles, from the WikiText-2 dataset by Stephen Merity
  and others (Salesforce Research), under the Creative Commons Attribution-ShareAlike license. We put them in lower case, and
  left out the sentences with unknown words.
- `words.npz`: vectors of 100 numbers from GloVe, by Pennington, Socher and Manning (Stanford), learned from six billion
  words of Wikipedia and newspapers (public domain dedication, PDDL). We took them from the package
  wink-embeddings-sg-100d (MIT license), and kept the most frequent words, plus some about food, places and culture.
  Rude and adult words, and some political ones, were taken out.
