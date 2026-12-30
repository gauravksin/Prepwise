import streamlit as st

page = st.navigation(
    [
        st.Page('form.py', title='Interview prep', icon=':material/work:', default=True),
        st.Page('interview.py', title='Your interview', icon=':material/forum:'),
        st.Page('feedback.py', title='Your feedback', icon=':material/analytics:'),
    ],
    position='hidden',
)
page.run()