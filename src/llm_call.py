import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

from pydantic import BaseModel, Field


class QuestionSet(BaseModel):
    questions: list[str] = Field(min_length=1)

load_dotenv()

PROMPT_FILE = Path(__file__).parent / 'prompts' / 'questions.md'
QUESTION_COUNT = 10  # Keep in step with prompts/questions.md

def build_input(company: str, job_title: str, job_desc: str, cv_text: str) -> str:
    """Combine the interview details into one labelled text block."""
    return f"""<company>{company}</company>
                <job_title>{job_title}</job_title>
                <job_desc>{job_desc}</job_desc>
                <cv>{cv_text}</cv>"""  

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


def generate_questions(company: str, job_title: str, job_desc: str, cv_text: str) -> list[str]:
    '''Ask the LLM for tailored interview questions.'''
    client=create_client()
    response = client.responses.parse(
        model=get_setting('OPENROUTER_MODEL'),
        instructions=PROMPT_FILE.read_text(encoding='utf-8'),
        input=build_input(company, job_title, job_desc, cv_text),
        text_format=QuestionSet,
    )
    if response.output_parsed is None:
        raise ValueError('The model returned no questions.')

    questions = response.output_parsed.questions
    if len(questions) != QUESTION_COUNT:
        raise ValueError(f'Expected {QUESTION_COUNT} questions, but got {len(questions)}.')
    return questions
