"""Benchmark substring search algorithms on supplied text files."""
from __future__ import annotations

import json
import statistics
import timeit
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List

from .algorithms import ALGORITHMS, SearchFunction

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"


@dataclass(frozen=True)
class PatternCase:
    label: str
    pattern: str
    should_exist: bool


@dataclass(frozen=True)
class TextBenchmark:
    name: str
    path: Path
    cases: List[PatternCase]


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def run_timeit(search: SearchFunction, text: str, pattern: str, *, repeat: int = 7, number: int = 1) -> float:
    timer = timeit.Timer(lambda: search(text, pattern))
    runs = timer.repeat(repeat=repeat, number=number)
    return statistics.mean(runs) / number


def verify_case(search: SearchFunction, text: str, case: PatternCase) -> None:
    result = search(text, case.pattern)
    if case.should_exist and result < 0:
        raise AssertionError(
            f"Algorithm {search.__name__} failed to find expected pattern '{case.label}'."
        )
    if not case.should_exist and result >= 0:
        raise AssertionError(
            f"Algorithm {search.__name__} unexpectedly found pattern '{case.label}'."
        )


def benchmark_texts(text_specs: Iterable[TextBenchmark]) -> Dict[str, Dict[str, Dict[str, float]]]:
    summary: Dict[str, Dict[str, Dict[str, float]]] = {}

    for spec in text_specs:
        text = load_text(spec.path)
        summary[spec.name] = {}
        for case in spec.cases:
            if case.should_exist:
                assert case.pattern in text, f"Pattern '{case.label}' not present in text '{spec.name}'."
            else:
                assert case.pattern not in text, f"Pattern '{case.label}' unexpectedly present in text '{spec.name}'."

            summary[spec.name][case.label] = {}

            for alg_name, alg in ALGORITHMS.items():
                verify_case(alg, text, case)
                elapsed = run_timeit(alg, text, case.pattern)
                summary[spec.name][case.label][alg_name] = elapsed

    return summary


def save_results(results: Dict[str, Dict[str, Dict[str, float]]]) -> None:
    RESULTS_DIR.mkdir(exist_ok=True, parents=True)
    output_path = RESULTS_DIR / "benchmark_results.json"
    with output_path.open("w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)


def print_summary(results: Dict[str, Dict[str, Dict[str, float]]]) -> None:
    for text_name, cases in results.items():
        print(f"\n=== {text_name} ===")
        for case_label, timings in cases.items():
            fastest = min(timings, key=timings.get)
            print(f"  Pattern: {case_label}")
            for alg_name, elapsed in sorted(timings.items(), key=lambda item: item[1]):
                print(f"    {alg_name:<20} {elapsed * 1000:.4f} ms")
            print(f"  → Fastest: {fastest}\n")


def main() -> None:
    article1 = TextBenchmark(
        name="Article 1",
        path=DATA_DIR / "article1.txt",
        cases=[
            PatternCase(
                label="Existing intro phrase",
                pattern="������������ �������̲�",
                should_exist=True,
            ),
            PatternCase(
                label="Missing invented",
                pattern="вигаданий_підрядок",
                should_exist=False,
            ),
        ],
    )

    article2 = TextBenchmark(
        name="Article 2",
        path=DATA_DIR / "article2.txt",
        cases=[
            PatternCase(
                label="Existing 'рекомендаційної системи'",
                pattern="рекомендаційної системи",
                should_exist=True,
            ),
            PatternCase(
                label="Missing invented",
                pattern="несуществующий_рядок",
                should_exist=False,
            ),
        ],
    )

    results = benchmark_texts([article1, article2])
    save_results(results)
    print_summary(results)


if __name__ == "__main__":
    main()
