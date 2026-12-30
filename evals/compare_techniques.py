"""Compare five prompting techniques on the scoring cases. Makes 15 paid LLM calls."""

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from openai import OpenAIError

from evals.scoring_eval import CASES, DETAILS, average_per_answer
from src.evaluation import check_feedback, request_feedback

ROUNDS = 3
TECHNIQUES = ['zero_shot', 'few_shot', 'chain_of_thought', 'persona', 'checklist']
RESULTS_FILE = Path(__file__).parent / 'technique_results.csv'


def run_once(technique: str, round_number: int) -> list[dict]:
    """Score every case once and return one row per case."""
    start = time.perf_counter()
    try:
        response = request_feedback(
            DETAILS,
            [case[1] for case in CASES],
            [case[2] for case in CASES],
            technique,
        )
        averages = average_per_answer(check_feedback(response.output_parsed, len(CASES)))
    except (OpenAIError, ValueError) as error:
        print(f'{technique}, round {round_number} failed: {error}')
        return []

    seconds = time.perf_counter() - start
    return [
        {
            'technique': technique,
            'round': round_number,
            'case': name,
            'score': round(average, 2),
            'passed': low <= average <= high,
            'input_tokens': response.usage.input_tokens,
            'output_tokens': response.usage.output_tokens,
            'seconds': round(seconds, 1),
        }
        for (name, _, _, low, high), average in zip(CASES, averages)
    ]


def summarise(results: pd.DataFrame) -> pd.DataFrame:
    """Return one row per technique."""
    spread = results.groupby(['technique', 'case'])['score'].agg(lambda s: s.max() - s.min())
    groups = results.groupby('technique')
    return pd.DataFrame(
        {
            'rounds': groups['round'].nunique(),
            'passed': groups['passed'].sum(),
            'checks': groups['passed'].count(),
            'average_spread': spread.groupby('technique').mean().round(2),
            'input_tokens': groups['input_tokens'].mean().round(),
            'output_tokens': groups['output_tokens'].mean().round(),
            'seconds': groups['seconds'].mean().round(1),
        }
    ).reindex(TECHNIQUES)


def main() -> None:
    """Run every technique, save the results and print a summary."""
    runs = [(technique, number) for number in range(1, ROUNDS + 1) for technique in TECHNIQUES]
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = [row for result in pool.map(lambda run: run_once(*run), runs) for row in result]
    if not rows:
        print('Every call failed, so there are no results to compare.')
        return

    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_FILE, index=False)
    print(summarise(results).to_string())
    print('\nAverage score for each case')
    table = results.pivot_table(index='case', columns='technique', values='score', sort=False)
    print(table.round(1).to_string())
    print('\nFailed checks')
    print(results.loc[~results['passed'], ['technique', 'round', 'case', 'score']].to_string(index=False))


if __name__ == '__main__':
    main()
