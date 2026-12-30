import pandas as pd
import streamlit as st

from src.evaluation import LABELS, average_scores, overall_score
from src.report import SAMPLE_NOTE, build_report

if 'feedback' not in st.session_state:
    st.switch_page('interview.py')

feedback = st.session_state['feedback']
averages = average_scores(feedback.answers)

st.title('Your feedback')
st.caption(f"Question difficulty: {st.session_state['difficulty']}")

if averages:
    st.metric('Overall score', f'{overall_score(averages)} / 5', border=True)
st.markdown(feedback.summary)

st.header('Scores by criterion')
chart_data = pd.DataFrame(
    {
        'Criterion': [LABELS[name] for name in averages],
        'Score': list(averages.values()),
    }
)
st.echarts_chart(
    {
        'dataset': {'source': chart_data},
        'tooltip': {},
        'grid': {'containLabel': True},
        'xAxis': {'type': 'value', 'min': 0, 'max': 5},
        'yAxis': {'type': 'category', 'inverse': True},
        'series': [
            {
                'type': 'bar',
                'encode': {'x': 'Score', 'y': 'Criterion'},
                'label': {'show': True, 'position': 'right'},
            }
        ],
    },
    height=280,
    alt='Average score out of 5 for each criterion',
)

for name, label in LABELS.items():
    st.markdown(f'**{label}:** {getattr(feedback.criteria, name)}')

strengths_col, improvements_col = st.columns(2)
with strengths_col.container(border=True, height='stretch'):
    st.subheader('Strengths', icon=':material/thumb_up:')
    for strength in feedback.strengths:
        st.markdown(f'- {strength}')
with improvements_col.container(border=True, height='stretch'):
    st.subheader('To improve', icon=':material/trending_up:')
    for improvement in feedback.improvements:
        st.markdown(f'- {improvement}')

st.header('Question by question')
feedback_by_number = {item.question_number: item for item in feedback.answers}
answers = st.session_state['answers']
for number, question in enumerate(st.session_state['questions'], start=1):
    with st.expander(f'Question {number}: {question}'):
        item = feedback_by_number.get(number)
        if item is None:
            st.caption('No feedback available')
            continue
        st.markdown(f'**Your answer:** {answers[number - 1]}')
        for name, label in LABELS.items():
            score = getattr(item.scores, name)
            st.markdown(f'- {label}: {"Not applicable" if score is None else f"{score}/5"}')
        st.markdown(f'**Feedback:** {item.comment}')
        st.markdown('**Sample answer:**')
        st.info(item.sample_answer, icon=':material/lightbulb:')
        st.caption(SAMPLE_NOTE)
        st.markdown(f'**Why it is better:** {item.why_better}')

details = st.session_state['interview_details']
report = build_report(
    details['company'],
    details['job_title'],
    st.session_state['difficulty'],
    st.session_state['questions'],
    answers,
    feedback,
)
with st.container(horizontal=True):
    st.download_button(
        'Download PDF report',
        data=report,
        file_name='interview-report.pdf',
        mime='application/pdf',
        type='primary',
        icon=':material/download:',
        on_click='ignore',
    )
    start_new = st.button('Start a new interview', icon=':material/refresh:')

if start_new:
    st.session_state.clear()
    st.switch_page('form.py')