"""Count characters in first-appearance order."""


def frequencies(text: str) -> dict[str, int]:
    """Count the occurences of each character in text.

    Args:
        text: A nonempty string to count characters in.

    Returns:
        A dictionary mapping each character to its occurrence count such 
        that keys are ordered by first appearence of character in text.
    """
    
    # require: text is nonempty.
    # ensure: the keys are arranged the characters in first-appearance order,
    #         each value counts its key, and the counts sum to len(text).
    
    dictionary = {}
    
    for character in text:
        dictionary[character] = dictionary.get(character,0) + 1

    return dictionary