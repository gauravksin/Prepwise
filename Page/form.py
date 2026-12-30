import logging

import pymupdf
import streamlit as st
from openai import OpenAIError

from src.cv import PasswordProtectedError, extract_cv_text
from src.llm_call import generate_questions
from src.validation import find_missing_fields


text_col, image_col = st.columns([2, 1], vertical_alignment='center')
text_col.title('Practice for your next interview!')
text_col.caption('Add your CV and the job details to get tailored interview questions.')
image_col.image('assets/hero.svg', alt='', width='stretch')

with st.form(key='details_form'):
    company_col, role_col = st.columns(2)
    company = company_col.text_input(label='Company name',placeholder='ABC Company')
    job_title = role_col.text_input(label='Job title',placeholder='Senior Python Developer')
    job_desc = st.text_area(label='Job description',width='stretch',height=150)
    cv_file = st.file_uploader('Upload your CV',type=['pdf'])
    st.caption(
        'Your CV text, job details and answers are sent to OpenRouter and the '
        'AI model provider to create your questions and feedback.'
    )

    submitted = st.form_submit_button(
        'Ask me questions',
        type='primary',
        icon=':material/forum:',
        width='stretch'
    )

if submitted:
    missing = find_missing_fields(company,job_title,job_desc,cv_file)
    if missing:
        st.error(f'Please provide: {', '.join(missing)}',
                 icon=':material/error:')
    else:
        try:
            with st.spinner('Preparing your questions...'):
                details = {
                    'company': company.strip(),
                    'job_title': job_title.strip(),
                    'job_desc': job_desc.strip(),
                    'cv_text': extract_cv_text(cv_file.getvalue()),
                }
                if details['cv_text']:
                    st.session_state['interview_details'] = details
                    questions = generate_questions(**details)
                    st.session_state['questions'] = questions
                    st.session_state['answers'] = [''] * len(questions)
                    st.session_state['current_question'] = 0
                    st.switch_page('interview.py')
                else:
                    st.error('No text found. Your CV may be a scanned image.')
        except pymupdf.FileDataError:
            st.error("We couldn't read that PDF. Please try another file.")
        except PasswordProtectedError:
            st.error('Your CV is password-protected. Please upload a copy without a password.')
        except (OpenAIError, ValueError):
            logging.exception('Could not generate questions')
            st.error("We couldn't generate questions. Please try again.")

