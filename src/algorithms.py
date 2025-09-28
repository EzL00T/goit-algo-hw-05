"""Implementations of substring search algorithms for benchmarking."""
from __future__ import annotations

from typing import Callable, Dict


SearchFunction = Callable[[str, str], int]


def boyer_moore_search(text: str, pattern: str) -> int:
    """Return the index of the first match of pattern in text using Boyer-Moore.

    Implements both the bad-character and good-suffix heuristics. Returns -1 if
    the pattern does not occur. Empty pattern returns 0 by convention.
    """

    m = len(pattern)
    n = len(text)

    if m == 0:
        return 0
    if m > n:
        return -1

    bad_char: Dict[str, int] = {char: idx for idx, char in enumerate(pattern)}

    # Good suffix preprocessing
    shift = [0] * (m + 1)
    border_pos = [0] * (m + 1)

    _preprocess_strong_suffix(shift, border_pos, pattern, m)
    _preprocess_case2(shift, border_pos, m)

    s = 0  # shift of the pattern relative to text
    while s <= n - m:
        j = m - 1

        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1

        if j < 0:
            return s

        bad_char_shift = j - bad_char.get(text[s + j], -1)
        good_suffix_shift = shift[j + 1]
        s += max(1, bad_char_shift, good_suffix_shift)

    return -1


def _preprocess_strong_suffix(shift: list[int], border_pos: list[int], pattern: str, m: int) -> None:
    i = m
    j = m + 1
    border_pos[i] = j

    while i > 0:
        while j <= m and pattern[i - 1] != pattern[j - 1]:
            if shift[j] == 0:
                shift[j] = j - i
            j = border_pos[j]
        i -= 1
        j -= 1
        border_pos[i] = j


def _preprocess_case2(shift: list[int], border_pos: list[int], m: int) -> None:
    j = border_pos[0]
    for i in range(m + 1):
        if shift[i] == 0:
            shift[i] = j
        if i == j:
            j = border_pos[j]


def knuth_morris_pratt_search(text: str, pattern: str) -> int:
    """Return index of first occurrence using the KMP algorithm, or -1."""

    m = len(pattern)
    n = len(text)

    if m == 0:
        return 0
    if m > n:
        return -1

    lps = _compute_lps_array(pattern)
    i = j = 0

    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
            if j == m:
                return i - j
        else:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return -1


def _compute_lps_array(pattern: str) -> list[int]:
    length = 0
    lps = [0] * len(pattern)
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1

    return lps


def rabin_karp_search(text: str, pattern: str) -> int:
    """Return index of first occurrence using the Rabin-Karp algorithm, or -1."""

    m = len(pattern)
    n = len(text)

    if m == 0:
        return 0
    if m > n:
        return -1

    base = 256
    modulus = 1_000_000_007

    high_order = pow(base, m - 1, modulus)
    pattern_hash = 0
    window_hash = 0

    for i in range(m):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % modulus
        window_hash = (base * window_hash + ord(text[i])) % modulus

    for i in range(n - m + 1):
        if pattern_hash == window_hash:
            if text[i : i + m] == pattern:
                return i
        if i < n - m:
            window_hash = (
                (window_hash - ord(text[i]) * high_order) * base + ord(text[i + m])
            ) % modulus
            if window_hash < 0:
                window_hash += modulus

    return -1


ALGORITHMS: Dict[str, SearchFunction] = {
    "Boyer-Moore": boyer_moore_search,
    "Knuth-Morris-Pratt": knuth_morris_pratt_search,
    "Rabin-Karp": rabin_karp_search,
}
