# PrepWise

**Tailored interview questions. Honest feedback.**

Practise for a specific job interview. Upload your CV, add the job details, answer
tailored questions and get structured feedback on how you did.

Built with Streamlit, Pydantic and OpenRouter as a personal learning project.

<!-- Add a screenshot here, for example: ![Feedback page](docs/feedback.png) -->

## Features

- Generates interview questions from your CV and the job description
- Offers easy, medium and hard questions. Answers are scored the same way at every level
- Shows one question at a time, and lets you go back and edit your answers
- Scores each answer from 0 to 5 on five criteria:

| Criterion | What it checks |
|---|---|
| Answer relevance | Does it answer the question? |
| CV evidence | Is it backed up by experience from your CV? |
| Technical depth | Is it accurate and detailed? Skipped for non-technical questions |
| Clarity | Is it well organised and easy to follow? |
| Impact | Does it give specific results? |

- Creates a report with an overall score, a chart, strengths, improvements and
  feedback on every answer
- Gives a sample answer to every question and explains why it is better. It is based on
  your CV and answers, with placeholders for missing details
- Lets you download the report as a PDF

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
  privacy.py        Removes contact details and your name from the CV text
  safety.py         Limits what prompt injection can do
  validation.py     Checks for missing form fields
  llm_call.py       Connects to OpenRouter and generates questions
  evaluation.py     Assesses answers and calculates scores
  report.py         Builds the downloadable report
  prompts/          LLM instructions, kept separate from the code
evals/
  scoring_eval.py    Checks that made-up answers get sensible scores
  injection_eval.py  Tries prompt injection attacks
  input_check_eval.py  Checks which form inputs are accepted
  compare_techniques.py  Compares five prompting techniques
  technique_results.csv  Results of that comparison
  judge_eval.py  Uses a second LLM to judge how helpful the feedback is
  judge_results.csv  Verdicts and reasons from the judge
assets/
  hero.svg          Image on the first page
docs/
  PROJECT_SPEC.md   Requirements
  jailbreak_results.xlsx  Results of the jailbreak tests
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

## Guardrails

The CV, job description and answers are untrusted text, and so are the LLM's
replies. These checks limit prompt injection, data leaks and unexpected costs:

| Type | What the app does |
|---|---|
| Input | Removes contact details from the CV, escapes `<` and `>` so text can't break out of its prompt tags, and limits text and file sizes |
| Input | Asks the model to check the job title, CV and job description, and stays on the form if any of them is gibberish, unrelated or contains an attack |
| Prompt | Tells the model to treat the supplied text as information, and to ignore requests for a particular score or an unrelated task |
| Output | Validates the structure with Pydantic, and disables links, images and HTML in the LLM's text, and shortens text that is too long |
| System | Gives the model no tools, limits the length of its replies and restricts which providers can be used |

Prompt rules can't be guaranteed, so the other checks are enforced outside the
prompt. They reduce the risk of prompt injection but don't remove it. Setting a
spending limit on your OpenRouter API key is also recommended.

They are written in plain Python and Pydantic. A guardrails framework would add
dependencies without much benefit for a single-user app whose model can't take
actions.

## Choosing a prompting technique

I tested five versions of the feedback prompt with `anthropic/claude-sonnet-5.5`.
Each one scored the same 12 made-up answers three times. The rubric and security
rules stayed the same, so only the technique changed.

| Technique | Checks passed | Score spread | Output tokens | Seconds |
|---|---|---|---|---|
| Zero-shot | 36/36 | 0.13 | 3,685 | 25.3 |
| **Few-shot (used in the app)** | 36/36 | 0.08 | 2,658 | 18.2 |
| Chain-of-thought | 36/36 | 0.22 | 4,470 | 31.7 |
| Persona | 36/36 | 0.12 | 3,857 | 26.5 |
| Checklist | 36/36 | 0.12 | 4,118 | 28.3 |

Score spread is how much an answer's score moved between rounds, so lower is
steadier. Tokens and seconds are averages per call.

Scoring accuracy was equal, so I compared how helpful the feedback was. A second LLM,
`google/gemini-3.8-flash-20260902`, judged zero-shot against few-shot, the fastest
option. It compared feedback on 8 answers over three rounds, and saw each pair in
both orders.

| Criterion | Few-shot better | Tie | Zero-shot better |
|---|---|---|---|
| Accurate | 3 | 44 | 1 |
| Specific | 10 | 34 | 4 |
| Actionable | 18 | 25 | 5 |

The judge gave the same verdict in both orders 88% of the time, and always rejected
deliberately bad feedback.

**Decision:** I first preferred zero-shot after reading one reply from each. The judge
didn't support that, so I switched to few-shot. Its feedback was at least as good, and
it used 28% fewer output tokens and 28% less time.

**Limits:** the scoring cases were too easy to separate the techniques, and the judge
is one model looking at 8 answers. Most verdicts were ties, and few-shot didn't lead in
every round. Both tests were done before sample answers replaced improvement tips. Other small changes were made to the prompt during and after these tests.

The main prompt is `src/prompts/feedback.md`. The other techniques are added to it from
`src/prompts/feedback_techniques/`.

## Evals

The first three scripts check the prompts against the real model, using made-up data.
Run them from the project root after changing a prompt or switching models:

```
uv run python -m evals.scoring_eval
uv run python -m evals.injection_eval
uv run python -m evals.input_check_eval
uv run python -m evals.compare_techniques
uv run python -m evals.judge_eval
```

They make 17 paid LLM calls in total. The technique comparison makes 15 and the judge
makes 13. LLM output varies, so rerun a failed check before changing anything. A pass doesn't guarantee that every attack will fail.

The jailbreak attempts and their results are in `docs/jailbreak_results.xlsx`.

## Privacy

Your CV text, job details and answers are sent to OpenRouter and the provider of
the model you choose, so check their data policies first. The app doesn't save
them to disk itself. API keys and PDFs are excluded from git.

To limit what is shared, the app:

- replaces email addresses, web links and most European phone numbers in your CV
  before sending it. Your name is removed too if you enter it in the form. Postal
  addresses and employers are not removed.
- clears your CV text, job details, answers and feedback from the session when you
  start again.
- asks OpenRouter to use only providers that don't collect data or routinely
  store prompts. Some models may be unavailable as a result.

## Limitations

- Scanned CVs aren't supported, because the PDF must contain selectable text.
- CVs can be up to 5 MB and 20,000 characters, job descriptions up to 10,000
  characters and answers up to 3,000.
- Refreshing the browser clears the interview.
- Scores are AI-generated and can vary, so treat them as guidance.
- Sample answers can include steps you didn't take, so check them against your own
  experience.
- Answers are typed, so spoken delivery isn't assessed.
