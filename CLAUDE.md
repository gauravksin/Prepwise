
# CLAUDE.md

## Project
A personal AI Interview Coach built with Streamlit, Python and OpenRouter.

User flow:
1. Upload CV and enter company, role and job description.
2. Answer generated interview questions.
3. Receive AI-generated feedback and assessment.

This is a small portfolio project. Prioritise simplicity,
readability and learning over scalability or abstraction.

## Documentation
- `docs/PROJECT_SPEC.md` contains application requirements
- Consult it before implementing features
- Discuss unclear requirements and significant decisions
  with the user

## Working Style
The user is learning Streamlit and AI engineering.

- Explain concepts before implementing them.
- Prefer teaching over generating large amounts of code.
- Break tasks into small steps.
- Let the user implement code where practical.
- Explain technical decisions and trade-offs.
- Do not implement unrequested features.
- Explain how to test changes.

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
- Avoid custom CSS and `unsafe_allow_html`
- Use Material icons rather than emoji.
- Check API compatibility with Streamlit 1.69.0.

## LLM Integration
- Keep application prompts separate from Python code
- Validate structured LLM responses
- Handle API failures
- Never hardcode API keys

## Privacy
Never commit CVs, API keys or `.streamlit/secrets.toml`