import logging

import pymupdf
import streamlit as st
from openai import OpenAIError

from src.cv import MAX_CV_CHARS, PasswordProtectedError, extract_cv_text
from src.llm_call import DIFFICULTIES, InvalidInputError, generate_questions
from src.privacy import redact_contact_details, redact_name
from src.validation import find_missing_fields


text_col, image_col = st.columns([2, 1], vertical_alignment='center')
text_col.title('PrepWise')
text_col.markdown('**Your AI interview coach for tailored questions and feedback.**')
text_col.caption('Add your CV and the job details to start practising.')
image_col.image('assets/hero.svg', alt='', width='stretch')

with st.form(key='details_form'):
    company_col, role_col = st.columns(2)
    company = company_col.text_input(label='Company name',placeholder='ABC Company',max_chars=100)
    job_title = role_col.text_input(label='Job title',placeholder='Senior Python Developer',max_chars=100)
    job_desc = st.text_area(label='Job description',width='stretch',height=150,max_chars=10_000)
    difficulty = st.radio(
        'Question difficulty',
        DIFFICULTIES,
        index=DIFFICULTIES.index('Medium'),
        captions=['Core concepts', 'Matches the job', 'Trade-offs and edge cases'],
        horizontal=True,
    )
    cv_file = st.file_uploader('Upload your CV',type=['pdf'],max_upload_size=5)
    name = st.text_input(
        'Your name (optional)',
        max_chars=100,
        help='Used only to remove your name from the CV text. It is not saved or sent.',
    )
    st.caption(
        'Disclaimer: Your CV text, job details and answers are sent to OpenRouter and the '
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
                cv_text = redact_contact_details(extract_cv_text(cv_file.getvalue()))
                details = {
                    'company': company.strip(),
                    'job_title': job_title.strip(),
                    'job_desc': job_desc.strip(),
                    'cv_text': redact_name(cv_text, name),
                }
                if len(details['cv_text']) > MAX_CV_CHARS:
                    st.error(f'Your CV is too long. The limit is {MAX_CV_CHARS:,} characters.')
                elif details['cv_text']:
                    questions = generate_questions(**details, difficulty=difficulty)
                    st.session_state['interview_details'] = details
                    st.session_state['difficulty'] = difficulty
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
        except InvalidInputError as error:
            st.error(
                f'Please check your {" and ".join(error.fields)}. Use genuine details, and remove '
                'any text that gives instructions to an AI.',
                icon=':material/error:',
            )
        except (OpenAIError, ValueError):
            logging.exception('Could not generate questions')
            st.error("We couldn't generate questions. Please try again.")

