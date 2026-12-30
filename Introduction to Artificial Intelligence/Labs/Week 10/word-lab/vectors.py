"""Part 3: arithmetic with words, in a latent space learned from billions of words.

vectors is a dictionary: vectors["tea"] is the vector of "tea", an array of numpy. Arrays of numpy add and
subtract as in mathematics: u + v, u - v. np.dot(u, v) is the scalar product, np.linalg.norm(u) the length.
"""
from typing import Any

import numpy as np

Array = Any      # an array of numpy
Vectors = dict[str, Array]


def similarity(u: Array, v: Array) -> float:
    """The cosine of the angle between u and v: 1 if they point the same way, about 0 if they are unrelated."""
    # TODO: the scalar product, divided by the two lengths.
    raise NotImplementedError("similarity")   # remove this line when you are done


def analogy(vectors: Vectors, a: str, b: str, c: str) -> Array:
    """The vector  a - b + c.  "Chinese is to China as ... is to Italy" is  Chinese - China + Italy."""
    # TODO: one line.
    raise NotImplementedError("analogy")   # remove this line when you are done


def closest(vectors: Vectors, target: Array, skip: list[str], n: int) -> list[tuple[float, str]]:
    """The n words whose vectors are the most similar to the target, from the most similar down, as pairs
    (similarity, word). Leave out the words in skip."""
    # TODO: make the list of all the pairs, sort it with sorted(..., reverse=True), and keep n.
    raise NotImplementedError("closest")   # remove this line when you are done


# (a, b, c, the answer that we expect):  a - b + c = ?     Some of them work, others do not.
ANALOGIES: dict[str, list[tuple[str, str, str, str]]] = {
    "peoples": [
        ("chinese", "china", "italy", "italian"),
        ("chinese", "china", "argentina", "argentine"),
        ("chinese", "china", "israel", "israeli"),
        ("chinese", "china", "mexico", "mexican"),
        ("chinese", "china", "egypt", "egyptian"),
    ],
    "places": [
        ("beijing", "china", "japan", "tokyo"),
        ("beijing", "china", "russia", "moscow"),
        ("guangzhou", "guangdong", "sichuan", "chengdu"),
        ("guangzhou", "guangdong", "hunan", "changsha"),
        ("shanghai", "china", "india", "mumbai"),
        ("yangtze", "china", "egypt", "nile"),
    ],
    "food and drink": [
        ("dumplings", "china", "italy", "ravioli"),
        ("dumplings", "china", "korea", "kimchi"),
        ("noodles", "china", "italy", "pasta"),
        ("tacos", "mexico", "china", "dumplings"),
        ("sushi", "japan", "china", "dumplings"),
        ("tea", "china", "brazil", "coffee"),
        ("vodka", "russia", "mexico", "tequila"),
        ("vodka", "russia", "france", "cognac"),
    ],
    "culture": [
        ("wushu", "china", "korea", "taekwondo"),
        ("karate", "japan", "china", "wushu"),
        ("erhu", "china", "india", "sitar"),
        ("kimono", "japan", "scotland", "kilt"),
        ("emperor", "china", "russia", "tsar"),
        ("temple", "buddhist", "muslim", "mosque"),
        ("panda", "china", "australia", "koala"),
        ("confucius", "china", "greece", "socrates"),
    ],
    "companies and money": [
        ("lenovo", "china", "korea", "samsung"),
        ("huawei", "china", "finland", "nokia"),
        ("yuan", "china", "japan", "yen"),
        ("yuan", "china", "russia", "rubles"),
    ],
    "family and grammar": [
        ("king", "man", "woman", "queen"),
        ("brother", "sister", "aunt", "uncle"),
        ("walked", "walk", "eat", "ate"),
        ("biggest", "big", "small", "smallest"),
        ("teacher", "school", "hospital", "doctor"),
    ],
    "mine": [      # yours: at least five. Try food, festivals, sports, music, companies, your home town...
    ],
}
