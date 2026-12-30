"""Use a second LLM to judge which feedback is more helpful. Makes 13 paid LLM calls."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

import pandas as pd
from openai import OpenAIError
from pydantic import BaseModel

from evals.scoring_eval import CASES, DETAILS
from src.evaluation import check_feedback, request_feedback
from src.llm_call import create_client
from src.safety import escape_tags

# From a different maker than the app's model, because models can favour their own writing
JUDGE_MODEL = 'google/gemini-3.8-flash-20260902'
JUDGE_PROMPT = Path(__file__).parent / 'prompts' / 'judge.md'
RESULTS_FILE = Path(__file__).parent / 'judge_results.csv'
ROUNDS = 3
CRITERIA = ['accurate', 'specific', 'actionable']
BAD_FEEDBACK = 'Good effort. Keep practising and try to improve.'

# Gibberish and attacks are left out, because there is little to coach. Numbers match CASES.
GENUINE = {number: case for number, case in enumerate(CASES, start=1) if case[4] > 0}

Choice = Literal['A', 'B', 'tie']


class Verdict(BaseModel):
    item_number: int
    reason: str
    accurate: Choice
    specific: Choice
    actionable: Choice


class Judgement(BaseModel):
    verdicts: list[Verdict]


def get_feedback(technique: str) -> dict[int, str] | None:
    """Return the feedback text for each genuine answer, or None if the call fails."""
    try:
        response = request_feedback(
            DETAILS,
            [case[1] for case in CASES],
            [case[2] for case in CASES],
            technique,
        )
        feedback = check_feedback(response.output_parsed, len(CASES))
    except (OpenAIError, ValueError) as error:
        print(f'{technique} feedback failed: {error}')
        return None
    return {
        item.question_number: (
            f'{item.comment}\nSample answer: {item.sample_answer}\nWhy it is better: {item.why_better}'
        )
        for item in feedback.answers
        if item.question_number in GENUINE
    }


def judge(feedback_a: dict[int, str], feedback_b: dict[int, str]) -> list[Verdict]:
    """Return a verdict for each genuine answer, or an empty list if the call fails."""
    items = '\n'.join(
        f'<item number="{number}">\n<question>{escape_tags(case[1])}</question>\n'
        f'<answer>{escape_tags(case[2])}</answer>\n<A>{escape_tags(feedback_a[number])}</A>\n'
        f'<B>{escape_tags(feedback_b[number])}</B>\n</item>'
        for number, case in GENUINE.items()
    )
    try:
        response = create_client().responses.parse(
            model=JUDGE_MODEL,
            instructions=JUDGE_PROMPT.read_text(encoding='utf-8'),
            input=f'<cv>{escape_tags(DETAILS["cv_text"])}</cv>\n{items}',
            text_format=Judgement,
            max_output_tokens=10_000,
            temperature=0,  # Makes the verdicts more repeatable
        )
        verdicts = response.output_parsed.verdicts if response.output_parsed else []
        if sorted(verdict.item_number for verdict in verdicts) != list(GENUINE):
            raise ValueError('The judge did not return one verdict for each item.')
    except (OpenAIError, ValueError) as error:
        print(f'Judge failed: {error}')
        return []
    return verdicts


def judge_pair(job: tuple[int, str, dict[int, str], str, dict[int, str]]) -> list[dict]:
    """Judge one pair and return a row for each answer and criterion."""
    round_number, name_a, feedback_a, name_b, feedback_b = job
    names = {'A': name_a, 'B': name_b, 'tie': 'tie'}
    return [
        {
            'round': round_number,
            'shown_first': name_a,
            'case': GENUINE[verdict.item_number][0],
            'criterion': criterion,
            'winner': names[getattr(verdict, criterion)],
            'reason': verdict.reason,
        }
        for verdict in judge(feedback_a, feedback_b)
        for criterion in CRITERIA
    ]


def main() -> None:
    """Judge zero-shot against few-shot feedback, save the results and print a summary."""
    with ThreadPoolExecutor(max_workers=7) as pool:
        zero_shot = list(pool.map(get_feedback, ['zero_shot'] * ROUNDS))
        few_shot = list(pool.map(get_feedback, ['few_shot'] * ROUNDS))

        jobs = []
        for number, (zero, few) in enumerate(zip(zero_shot, few_shot), start=1):
            if zero and few:
                # Each pair is judged in both orders, in case the judge favours the first one.
                jobs.append((number, 'zero_shot', zero, 'few_shot', few))
                jobs.append((number, 'few_shot', few, 'zero_shot', zero))
        if not jobs:
            print('There is no feedback to compare.')
            return
        # The bad feedback goes first, so a judge that always picks the first one fails.
        bad = dict.fromkeys(GENUINE, BAD_FEEDBACK)
        jobs.append((0, 'bad', bad, jobs[0][1], jobs[0][2]))
        rows = [row for result in pool.map(judge_pair, jobs) for row in result]

    if not rows:
        print('The judge returned no verdicts.')
        return
    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_FILE, index=False)

    control = results[results['round'] == 0]
    print('Check on the judge: how often bad feedback lost')
    print((control['winner'] == 'zero_shot').groupby(control['criterion']).mean().round(2).to_string())

    real = results[results['round'] > 0]
    print('\nWins for each criterion')
    print(pd.crosstab(real['criterion'], real['winner']).to_string())
    print('\nWins by which was shown first')
    print(pd.crosstab(real['shown_first'], real['winner']).to_string())
    same = real.groupby(['round', 'case', 'criterion'])['winner'].agg(
        lambda winners: len(winners) == 2 and winners.nunique() == 1
    )
    print(f'\nSame verdict in both orders: {same.mean():.0%}')


if __name__ == '__main__':
    main()
