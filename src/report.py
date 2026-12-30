from textwrap import indent

from src.evaluation import (
    LABELS,
    AnswerFeedback,
    InterviewFeedback,
    average_scores,
    overall_score,
)


def format_list(items: list[str]) -> str:
    """Return the items as Markdown bullet points."""
    return '\n'.join(f'- {item}' for item in items)


def format_question(question: str, answer: str, item: AnswerFeedback) -> str:
    """Return the report section for one question."""
    scores = []
    for name, label in LABELS.items():
        score = getattr(item.scores, name)
        scores.append(f'{label}: {"Not applicable" if score is None else f"{score}/5"}')

    # Quoting every line stops symbols in the answer from changing the report's layout.
    quoted_answer = indent(answer, '> ', lambda line: True)
    return f"""### Question {item.question_number}: {question}

**Your answer:**

{quoted_answer}

{format_list(scores)}

**Feedback:** {item.comment}

**How to improve:** {item.improvement}
"""


def build_report(
    company: str,
    job_title: str,
    questions: list[str],
    answers: list[str],
    feedback: InterviewFeedback,
) -> str:
    """Return the full interview report as Markdown."""
    averages = average_scores(feedback.answers)
    criteria = [
        f'**{LABELS[name]} ({score}/5):** {getattr(feedback.criteria, name)}'
        for name, score in averages.items()
    ]
    items = sorted(feedback.answers, key=lambda item: item.question_number)
    sections = [
        format_question(question, answer, item)
        for question, answer, item in zip(questions, answers, items)
    ]
    return f"""# Interview report

**Role:** {job_title} at {company}

**Overall score:** {overall_score(averages)} / 5

{feedback.summary}

## Scores by criterion

{format_list(criteria)}

## Strengths

{format_list(feedback.strengths)}

## To improve

{format_list(feedback.improvements)}

## Question by question

{'\n'.join(sections)}"""
