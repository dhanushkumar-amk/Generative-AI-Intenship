"""Simple measures of generated text."""
from .ngram import tokenize


def distinct_n(lines, n=2):
    """Share of n-grams that are unique, across all lines together.

    Tokenise each line with tokenize(). Count every n-gram of n consecutive
    tokens inside a line (do not join lines). Return
    (number of different n-grams) / (total number of n-grams), or 0.0 if
    there are no n-grams at all.
    Example: ["a b c .", "a b d ."] has 6 bigrams, 5 of them different -> 5/6.
    """
    ngrams = []
    for line in lines:
        toks = tokenize(line)
        for i in range(len(toks) - n + 1):
            ngrams.append(tuple(toks[i:i + n]))
    if not ngrams:
        return 0.0
    return len(set(ngrams)) / len(ngrams)


def copy_rate(generated, training_lines):
    """Share of generated lines that are exactly equal to a training line.

    Return 0.0 for an empty list.
    """
    if not generated:
        return 0.0
    train_set = set(training_lines)
    return sum(1 for line in generated if line in train_set) / len(generated)
