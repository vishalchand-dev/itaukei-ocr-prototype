from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ErrorMetrics:
    reference_units: int
    edit_distance: int
    error_rate: float


def _levenshtein(reference: list[str], hypothesis: list[str]) -> int:
    previous = list(range(len(hypothesis) + 1))
    for i, ref in enumerate(reference, start=1):
        current = [i]
        for j, hyp in enumerate(hypothesis, start=1):
            current.append(min(
                previous[j] + 1,
                current[j - 1] + 1,
                previous[j - 1] + (ref != hyp),
            ))
        previous = current
    return previous[-1]


def character_error_rate(reference: str, hypothesis: str) -> ErrorMetrics:
    reference_chars = list(reference)
    distance = _levenshtein(reference_chars, list(hypothesis))
    denominator = max(len(reference_chars), 1)
    return ErrorMetrics(len(reference_chars), distance, distance / denominator)


def word_error_rate(reference: str, hypothesis: str) -> ErrorMetrics:
    reference_words = re.findall(r"\S+", reference)
    hypothesis_words = re.findall(r"\S+", hypothesis)
    distance = _levenshtein(reference_words, hypothesis_words)
    denominator = max(len(reference_words), 1)
    return ErrorMetrics(len(reference_words), distance, distance / denominator)
