# CLAUDE.md

## Project
PrepWise is an AI interview coach built with Streamlit, Python and OpenRouter.

User flow:
1. Upload a CV and enter the company, job title, job description and difficulty.
2. Answer the generated interview questions.
3. Receive scored feedback and a downloadable report.

Prioritise simplicity and readability over scalability or abstraction.

## Documentation
- `docs/PROJECT_SPEC.md` contains the requirements and design decisions
- Consult it before implementing features, and stay within its scope
- Update it and `README.md` when behaviour changes

## Commands
Run these from the project root. `python -m` is needed so Python can find `src`.

- Install: `uv sync`
- Run the app: `uv run python -m streamlit run Page/app.py`
- Run an eval: `uv run python -m evals.scoring_eval`

Evals call the real model and cost money, so ask before running them.

## Structure
- `Page/`: Streamlit pages
- `src/`: business logic
- `src/prompts/`: LLM instructions
- `evals/`: checks against the real model

## Technology
- Python 3.14
- Streamlit 1.69.0
- uv
- OpenRouter

Use additional dependencies only when justified.

## Coding Conventions
- Follow PEP 8.
- Use type hints where appropriate.
- Prefer small, reusable functions.
- Avoid unnecessary abstractions.
- Handle errors explicitly.
- Keep UI and business logic separate.

## Streamlit
- Use `st.session_state` for persistent state.
- Remember that Streamlit reruns the script on interactions.
- Avoid custom CSS and `unsafe_allow_html`.
- Use Material icons rather than emoji.
- Check API compatibility with Streamlit 1.69.0.

## LLM Integration
- Keep prompts in `src/prompts/`, separate from Python code.
- Validate structured LLM responses with Pydantic.
- Treat user input and LLM output as untrusted. Use `escape_tags()` for text going
  into a prompt, and the text types in `src/safety.py` for LLM text that is displayed.
- Handle API failures.
- Never hardcode API keys.

## Privacy
- Never commit CVs, API keys, `.env` or `.streamlit/secrets.toml`.
- Use made-up data in evals and examples.
