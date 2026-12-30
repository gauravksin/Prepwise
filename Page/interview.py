import logging

import streamlit as st
from openai import OpenAIError

from src.evaluation import evaluate_interview


@st.dialog('Start again?')
def confirm_restart() -> None:
    """Ask before discarding the current interview."""
    st.markdown('Your CV text, job details, questions and answers will be deleted.')
    with st.container(horizontal=True):
        keep = st.button('Keep answering')
        discard = st.button('Delete and start again', type='primary')
    if keep:
        st.rerun()
    if discard:
        st.session_state.clear()
        st.switch_page('form.py')


if 'questions' not in st.session_state:
    st.switch_page('form.py')

details = st.session_state['interview_details']

st.title('Your interview')
st.caption(
    f"{details['job_title']} at {details['company']} | {st.session_state['difficulty']} questions"
)

questions = st.session_state['questions']
answers = st.session_state['answers']
index = st.session_state['current_question']
is_last = index == len(questions) - 1

st.progress((index + 1) / len(questions), text=f'Question {index + 1} of {len(questions)}')
st.subheader(questions[index])

with st.form(key=f'answer_form_{index}'):
    answer = st.text_area('Your answer', value=answers[index], height=200, max_chars=3_000, key=f'answer_{index}')
    with st.container(horizontal=True, horizontal_alignment='distribute'):
        go_back = st.form_submit_button('Previous', disabled=index == 0)
        go_next = st.form_submit_button('Finish' if is_last else 'Save and next', type='primary')

if go_back or go_next:
    answers[index] = answer.strip()

    if go_back:
        st.session_state['current_question'] -= 1
        st.rerun()
    elif not answers[index]:
        st.warning('Please type an answer before continuing.', icon=':material/edit:')
    elif not is_last:
        st.session_state['current_question'] += 1
        st.rerun()
    else:
        try:
            with st.spinner('Reviewing your answers...'):
                st.session_state['feedback'] = evaluate_interview(details, questions, answers)
            st.switch_page('feedback.py')
        except (OpenAIError, ValueError):
            logging.exception('Could not prepare feedback')
            st.error("We couldn't prepare your feedback. Your answers are saved, so please try again.")

if st.button('Start again', icon=':material/arrow_back:'):
    confirm_restart()
