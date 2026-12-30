import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from pydantic import BaseModel

from src.safety import QuestionText, escape_tags


class InvalidInputError(Exception):
    """Raised when the job title, CV or job description is unusable or contains an attack."""

    def __init__(self, fields: list[str]) -> None:
        super().__init__(', '.join(fields))
        self.fields = fields


class QuestionSet(BaseModel):
    # The checks come first so the model makes them before writing questions.
    job_title_valid: bool
    cv_valid: bool
    job_desc_valid: bool
    questions: list[QuestionText]

    def invalid_fields(self) -> list[str]:
        """Return the names of the inputs that failed the check."""
        checks = {
            'job title': self.job_title_valid,
            'CV': self.cv_valid,
            'job description': self.job_desc_valid,
        }
        return [name for name, valid in checks.items() if not valid]

load_dotenv()

PROMPT_FILE = Path(__file__).parent / 'prompts' / 'questions.md'
DIFFICULTY_FOLDER = PROMPT_FILE.parent / 'difficulty'
DIFFICULTIES = ['Easy', 'Medium', 'Hard']  # Each has a file in prompts/difficulty
QUESTION_COUNT = 10  # Keep in step with prompts/questions.md
MAX_OUTPUT_TOKENS = 5_000

# How much the model thinks before replying: low, medium, high, xhigh or max.
# Temperature isn't set because the project's models don't support it.
REASONING_EFFORT = 'high'

# Only use providers that don't collect data or routinely store prompts.
PRIVACY_OPTIONS = {'provider': {'data_collection': 'deny', 'zdr': True}}

def build_input(company: str, job_title: str, job_desc: str, cv_text: str) -> str:
    """Combine the interview details into one labelled text block."""
    return f"""<company>{escape_tags(company)}</company>
                <job_title>{escape_tags(job_title)}</job_title>
                <job_desc>{escape_tags(job_desc)}</job_desc>
                <cv>{escape_tags(cv_text)}</cv>"""  

def get_setting(name: str) -> str:
    """Return a setting from the environment, or raise ValueError if it is missing."""
    value = os.getenv(name)
    if not value:
        raise ValueError(f'{name} is missing. Add it to your .env file.')
    return value


def create_client() -> OpenAI:
    """Return a client connected to OpenRouter."""
    return OpenAI(
        base_url='https://openrouter.ai/api/v1',
        api_key=get_setting('OPENROUTER_API_KEY'),
    )


def build_question_prompt(difficulty: str) -> str:
    """Return the question prompt with the instruction for the chosen difficulty."""
    if difficulty not in DIFFICULTIES:
        raise ValueError(f'Unknown difficulty: {difficulty}')
    difficulty_file = DIFFICULTY_FOLDER / f'{difficulty.lower()}.md'
    instruction = difficulty_file.read_text(encoding='utf-8').strip()
    return PROMPT_FILE.read_text(encoding='utf-8').replace('{difficulty}', instruction)


def generate_questions(
    company: str, job_title: str, job_desc: str, cv_text: str, difficulty: str = 'Medium'
) -> list[str]:
    '''Ask the LLM for tailored interview questions.'''
    client=create_client()
    response = client.responses.parse(
        model=get_setting('OPENROUTER_MODEL'),
        instructions=build_question_prompt(difficulty),
        input=build_input(company, job_title, job_desc, cv_text),
        text_format=QuestionSet,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        reasoning={'effort': REASONING_EFFORT},
        extra_body=PRIVACY_OPTIONS,
    )
    if response.output_parsed is None:
        raise ValueError('The model returned no questions.')

    invalid = response.output_parsed.invalid_fields()
    if invalid:
        raise InvalidInputError(invalid)

    questions = response.output_parsed.questions
    if len(questions) != QUESTION_COUNT:
        raise ValueError(f'Expected {QUESTION_COUNT} questions, but got {len(questions)}.')
    return questions
