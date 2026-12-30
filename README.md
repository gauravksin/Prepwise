# AI Interview Coach

Practise for a specific job interview. Upload your CV, add the job details, answer
tailored questions and get structured feedback on how you did.

Built with Streamlit, Pydantic and OpenRouter as a personal learning project.

<!-- Add a screenshot here, for example: ![Feedback page](docs/feedback.png) -->

## Features

- Generates interview questions from your CV and the job description
- Shows one question at a time, and lets you go back and edit your answers
- Scores each answer from 1 to 5 on five criteria:

| Criterion | What it checks |
|---|---|
| Answer relevance | Does it answer the question? |
| CV evidence | Is it backed up by experience from your CV? |
| Technical depth | Is it accurate and detailed? Skipped for non-technical questions |
| Clarity | Is it well organised and easy to follow? |
| Impact | Does it give specific results? |

- Creates a report with an overall score, a chart, strengths, improvements and
  feedback on every answer
- Lets you download the report as a Markdown file

## How it works

```mermaid
flowchart LR
    A[CV and job details] --> B[Extract CV text]
    B --> C[LLM writes questions]
    C --> D[You answer]
    D --> E[LLM scores answers]
    E --> F[Feedback report]
```

The app makes two LLM calls per interview: one to write the questions and one to
assess all the answers together.

## Getting started

You need Python 3.14, [uv](https://docs.astral.sh/uv/) and an
[OpenRouter](https://openrouter.ai/) API key. OpenRouter charges for usage,
depending on the model you choose.

1. Clone the repository and open its folder.

2. Install the dependencies:

   ```
   uv sync
   ```

3. Create a file called `.env` in the project root:

   ```
   OPENROUTER_API_KEY=your-key
   OPENROUTER_MODEL=anthropic/claude-sonnet-5.5
   ```

   You can use any
   [model that supports structured outputs](https://openrouter.ai/models?supported_parameters=structured_outputs).

4. Start the app from the project root:

   ```
   uv run python -m streamlit run Page/app.py
   ```

   Keep the `python -m` part. Without it, Python can't find the `src` folder.

<details>
<summary>Using pip instead of uv</summary>

Create and activate a virtual environment, then replace steps 2 and 4 with:

```
pip install -r requirements.txt
python -m streamlit run Page/app.py
```

</details>

## Project structure

```
Page/
  app.py            Entry point and page navigation
  form.py           CV upload and job details
  interview.py      Questions and answers
  feedback.py       Feedback report
src/
  cv.py             Extracts text from the PDF
  validation.py     Checks for missing form fields
  llm_call.py       Connects to OpenRouter and generates questions
  evaluation.py     Assesses answers and calculates scores
  report.py         Builds the downloadable report
  prompts/          LLM instructions, kept separate from the code
assets/
  hero.svg          Image on the first page
docs/
  PROJECT_SPEC.md   Requirements
```

## Design decisions

- **Structured LLM responses:** replies are validated with Pydantic, so the pages
  can rely on their structure.
- **Scores calculated in Python:** the LLM scores each answer, and the code works
  out the averages, so the totals always match the detail.
- **One assessment call:** answers are assessed together at the end. This keeps
  the interview uninterrupted and uses fewer calls than assessing them one by one.
- **No database:** everything is kept in Streamlit's session state, which suits a
  single-user app.

## Privacy

Your CV text, job details and answers are sent to OpenRouter and the provider of
the model you choose, so check their data policies first. The app doesn't save
them to disk itself. API keys and PDFs are excluded from git.

## Limitations

- Scanned CVs aren't supported, because the PDF must contain selectable text.
- Refreshing the browser clears the interview.
- Scores are AI-generated and can vary, so treat them as guidance.
- Answers are typed, so spoken delivery isn't assessed.
