# Project Specification

## Overview
PrepWise is an AI interview coach. It generates personalised interview questions
from a candidate's CV and a target job description, then scores the answers and
suggests improvements.

## Core User Journey

### 1. Setup
- Upload a CV (PDF).
- Enter the company name, job title and job description.
- Choose easy, medium or hard questions.
- Optionally enter a name to remove from the CV text.
- Stay on the form with a clear message if an input is missing, unreadable or unsuitable.

### 2. Interview
- Generate 10 questions: 5 technical, 3 behavioural and 2 about the CV.
- Display one question at a time.
- Allow users to type and edit answers.
- Preserve answers during navigation.

### 3. Assessment
- Score each answer from 0 to 5 on relevance, CV evidence, technical depth, clarity
  and impact.
- Show an overall score, strengths, improvements and feedback on every answer.
- Give a sample answer to every question, and explain why it is better. Never invent
  experience for the candidate.
- Provide the report as a PDF download.

## LLM Workflow
There are two LLM calls per interview:

1. Input check and question generation:
   CV + job details + difficulty → Input check result and interview questions.
2. Assessment:
   CV + job details + questions + answers → Scores and feedback.

Average scores are calculated in Python.

## Security and Privacy
- Remove contact details from the CV before sending it.
- Reject a job title, CV or job description that is gibberish, unrelated or contains
  instructions for the AI.
- Stay on the topic of interview preparation and ignore attempts to change the rules.
- Give 0 to answers that are gibberish, off topic or malicious.
- Prevent LLM text from loading images or creating links.
- Limit the length of inputs and LLM replies.
- Use only providers that don't collect data or routinely store prompts.
- Keep API credentials out of the code and git.

## Technology Stack
- Python
- Streamlit
- uv
- OpenRouter
- Pydantic
- PyMuPDF (PDF extraction)

## Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| Model | `anthropic/claude-sonnet-5.5` | Supports structured outputs and performed well in the evals |
| Prompting technique | Few-shot for feedback, zero-shot for questions | Five feedback techniques scored equally. An LLM judge found few-shot at least as helpful as zero-shot, and it was faster and cheaper |
| Difficulty | Set in the prompt | Model settings control thinking and cost, not how hard the questions are |
| Scoring | Same at every difficulty | A score always means the same quality of answer |
| Assessment | One call for all answers | Keeps the interview uninterrupted and uses fewer calls |
| Storage | Session state | Enough for a single user, and the app doesn't save the CV to disk |
| Guardrails | Plain Python, Pydantic and prompts | A framework adds little when the model can't take actions |

## Scope

In scope:
- CV processing.
- Personalised question generation.
- Text-based interview answers.
- AI-powered assessment.
- Evals for scoring, input checks, prompt injection and feedback quality.

Out of scope:
- Authentication.
- Multi-user support.
- Voice interviews.
- Video analysis.
- SaaS functionality.

## Constraints
- Single-user personal application.
- Simple modular architecture.
- Clean and intuitive UI.
- Avoid unnecessary infrastructure.
