from pathlib import Path

from pydantic import BaseModel, Field

from src.llm_call import build_input, create_client, get_setting

PROMPT_FILE = Path(__file__).parent / 'prompts' / 'feedback.md'

LABELS = {
    'relevance': 'Answer relevance',
    'cv_evidence': 'CV evidence',
    'technical_depth': 'Technical depth',
    'clarity': 'Clarity',
    'impact': 'Impact',
}


class Scores(BaseModel):
    relevance: int = Field(ge=1, le=5)
    cv_evidence: int = Field(ge=1, le=5)
    technical_depth: int | None = Field(ge=1, le=5)
    clarity: int = Field(ge=1, le=5)
    impact: int = Field(ge=1, le=5)


class CriteriaComments(BaseModel):
    relevance: str
    cv_evidence: str
    technical_depth: str
    clarity: str
    impact: str


class AnswerFeedback(BaseModel):
    question_number: int
    scores: Scores
    comment: str
    improvement: str


class InterviewFeedback(BaseModel):
    summary: str
    criteria: CriteriaComments
    strengths: list[str]
    improvements: list[str]
    answers: list[AnswerFeedback]


def format_answers(questions: list[str], answers: list[str]) -> str:
    """Combine the questions and answers into numbered, labelled items."""
    return '\n'.join(
        f'<item number="{number}">\n'
        f'<question>{question}</question>\n<answer>{answer}</answer>\n</item>'
        for number, (question, answer) in enumerate(zip(questions, answers), start=1)
    )


def evaluate_interview(
    details: dict[str, str], questions: list[str], answers: list[str]
) -> InterviewFeedback:
    """Ask the LLM to assess every answer."""
    response = create_client().responses.parse(
        model=get_setting('OPENROUTER_MODEL'),
        instructions=PROMPT_FILE.read_text(encoding='utf-8'),
        input=f'{build_input(**details)}\n{format_answers(questions, answers)}',
        text_format=InterviewFeedback,
    )
    feedback = response.output_parsed
    if feedback is None:
        raise ValueError('The model returned no feedback.')

    assessed = sorted(item.question_number for item in feedback.answers)
    expected = list(range(1, len(questions) + 1))
    if assessed != expected:
        raise ValueError(f'Expected feedback for questions {expected}, but got {assessed}.')
    return feedback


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