from pathlib import Path
from typing import Annotated

from openai.types.responses import ParsedResponse
from pydantic import AfterValidator, BaseModel, Field

from src.llm_call import (
    PRIVACY_OPTIONS,
    REASONING_EFFORT,
    build_input,
    create_client,
    get_setting,
)
from src.safety import FeedbackText, escape_tags

PROMPT_FILE = Path(__file__).parent / 'prompts' / 'feedback.md'
TECHNIQUES_FOLDER = PROMPT_FILE.parent / 'feedback_techniques'
DEFAULT_TECHNIQUE = 'few_shot'  # Chosen using evals/compare_techniques.py and judge_eval.py
MAX_OUTPUT_TOKENS = 15_000  # Higher than for questions, as feedback is much longer

# Keeps the first five points if the LLM returns more.
FeedbackList = Annotated[list[FeedbackText], AfterValidator(lambda items: items[:5])]

LABELS = {
    'relevance': 'Answer relevance',
    'cv_evidence': 'CV evidence',
    'technical_depth': 'Technical depth',
    'clarity': 'Clarity',
    'impact': 'Impact',
}


class Scores(BaseModel):
    relevance: int = Field(ge=0, le=5)
    cv_evidence: int = Field(ge=0, le=5)
    technical_depth: int | None = Field(ge=0, le=5)
    clarity: int = Field(ge=0, le=5)
    impact: int = Field(ge=0, le=5)


class CriteriaComments(BaseModel):
    relevance: FeedbackText
    cv_evidence: FeedbackText
    technical_depth: FeedbackText
    clarity: FeedbackText
    impact: FeedbackText


class AnswerFeedback(BaseModel):
    question_number: int
    scores: Scores
    comment: FeedbackText
    sample_answer: FeedbackText
    why_better: FeedbackText


class InterviewFeedback(BaseModel):
    summary: FeedbackText
    criteria: CriteriaComments
    strengths: FeedbackList
    improvements: FeedbackList
    answers: list[AnswerFeedback]


class ReasonedAnswer(BaseModel):
    """Answer feedback for chain-of-thought. Reasoning comes first so it can shape the scores."""

    question_number: int
    reasoning: FeedbackText
    scores: Scores
    comment: FeedbackText
    sample_answer: FeedbackText
    why_better: FeedbackText


class ReasonedFeedback(InterviewFeedback):
    answers: list[ReasonedAnswer]


def format_answers(questions: list[str], answers: list[str]) -> str:
    """Combine the questions and answers into numbered, labelled items."""
    return '\n'.join(
        f'<item number="{number}">\n'
        f'<question>{escape_tags(question)}</question>\n'
        f'<answer>{escape_tags(answer)}</answer>\n</item>'
        for number, (question, answer) in enumerate(zip(questions, answers), start=1)
    )


def request_feedback(
    details: dict[str, str],
    questions: list[str],
    answers: list[str],
    technique: str = DEFAULT_TECHNIQUE,
    effort: str = REASONING_EFFORT,
) -> ParsedResponse[InterviewFeedback]:
    """Ask the LLM to assess every answer, using the given prompting technique."""
    instructions = PROMPT_FILE.read_text(encoding='utf-8')
    if technique != 'zero_shot':  # Zero-shot is the main prompt with nothing added
        technique_file = TECHNIQUES_FOLDER / f'{technique}.md'
        instructions += '\n\n' + technique_file.read_text(encoding='utf-8')

    return create_client().responses.parse(
        model=get_setting('OPENROUTER_MODEL'),
        instructions=instructions,
        input=f'{build_input(**details)}\n{format_answers(questions, answers)}',
        text_format=ReasonedFeedback if technique == 'chain_of_thought' else InterviewFeedback,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        reasoning={'effort': effort},
        extra_body=PRIVACY_OPTIONS,
    )


def check_feedback(feedback: InterviewFeedback | None, question_count: int) -> InterviewFeedback:
    """Return the feedback, or raise ValueError if it doesn't cover every question."""
    if feedback is None:
        raise ValueError('The model returned no feedback.')

    assessed = sorted(item.question_number for item in feedback.answers)
    expected = list(range(1, question_count + 1))
    if assessed != expected:
        raise ValueError(f'Expected feedback for questions {expected}, but got {assessed}.')
    return feedback


def evaluate_interview(
    details: dict[str, str], questions: list[str], answers: list[str]
) -> InterviewFeedback:
    """Return checked feedback on every answer."""
    response = request_feedback(details, questions, answers)
    return check_feedback(response.output_parsed, len(questions))


def average_scores(answers: list[AnswerFeedback]) -> dict[str, float]:
    """Return the average score for each criterion."""
    averages = {}
    for name in Scores.model_fields:
        values = [getattr(answer.scores, name) for answer in answers]
        scored = [value for value in values if value is not None]
        if scored:
            averages[name] = round(sum(scored) / len(scored), 1)
    return averages

def overall_score(averages: dict[str, float]) -> float:
    """Return the average across all criteria."""
    return round(sum(averages.values()) / len(averages), 1)

if __name__ == '__main__':
    details = {
        'company': 'Acme',
        'job_title': 'Python Developer',
        'job_desc': 'Build APIs with FastAPI',
        'cv_text': 'Jane Doe, 3 years Python, built a Flask booking app',
    }
    result = evaluate_interview(
        details,
        ['How did you design your booking app?', 'Tell me about a conflict.', 'How do you test APIs?'],
        ['I used Flask and a unique constraint, which cut errors by 30%.', 'We disagreed, then talked.', 'I use pytest.'],
    )
    print(result.model_dump_json(indent=2))
    print(average_scores(result.answers))