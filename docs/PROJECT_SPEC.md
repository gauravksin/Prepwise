
# Project Specification

## Overview
Build a personal AI Interview Coach that generates
personalised interview questions using a candidate's CV
and a target job description.

## Core User Journey

### 1. Setup
- Upload CV (PDF).
- Enter company name.
- Enter job title.
- Enter job description.
- Extract CV text.

### 2. Interview
- Generate 10 relevant interview questions.
- Base questions on CV and job requirements.
- Display one question at a time.
- Allow users to type and edit answers.
- Preserve answers during navigation.

### 3. Assessment
- Evaluate individual answers using an LLM.
- Generate an overall performance assessment.
- Highlight strengths and weaknesses.
- Provide actionable improvement recommendations.

## Technology Stack
- Python
- Streamlit
- uv
- OpenRouter
- Pydantic
- PyMuPDF (PDF extraction)

## LLM Workflow
Three main interactions:

1. Question generation:
   CV + job details → Interview questions.

2. Answer evaluation:
   Question + candidate answer + job context → Feedback.

3. Overall assessment:
   Individual evaluations → Consolidated report.

## Scope

In scope:
- CV processing.
- Personalised question generation.
- Text-based interview answers.
- AI-powered assessment.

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
- Protect CV data and API credentials.
- Avoid unnecessary infrastructure.

## Open Decisions
Discuss with the user before finalising:
- LLM model selection.
- Question categories and difficulty.
- Evaluation criteria and scoring.
- Session state versus database persistence.
- Individual versus batch answer evaluation.

Do not assume these decisions have been made.
