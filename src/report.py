import re
from html import escape
from io import BytesIO

import pymupdf

from src.evaluation import (
    LABELS,
    AnswerFeedback,
    InterviewFeedback,
    average_scores,
    overall_score,
)

PAGE = pymupdf.paper_rect('a4')
MARGIN = 50
SAMPLE_NOTE = 'Check that the sample answer matches your own experience before using it.'
STYLES = """
body { font-family: sans-serif; font-size: 10.5px; color: #1E293B; line-height: 1.4; }
h1 { font-size: 22px; color: #4F46E5; }
h2 { font-size: 15px; color: #4F46E5; margin-top: 16px; }
h3 { font-size: 12px; margin-top: 14px; }
.sample { margin-left: 12px; color: #3730A3; }
"""


def format_text(text: str) -> str:
    """Return text as safe HTML, keeping line breaks, bold and code."""
    text = escape(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'`([^`\n]+)`', r'<code>\1</code>', text)
    return text.replace('\n', '<br>')


def format_list(items: list[str]) -> str:
    """Return the items as an HTML list."""
    return f'<ul>{"".join(f"<li>{format_text(item)}</li>" for item in items)}</ul>'


def format_question(question: str, answer: str, item: AnswerFeedback) -> str:
    """Return the report section for one question."""
    scores = []
    for name, label in LABELS.items():
        score = getattr(item.scores, name)
        scores.append(f'{label}: {"Not applicable" if score is None else f"{score}/5"}')

    return f"""
<h3>Question {item.question_number}: {format_text(question)}</h3>
<p><b>Your answer:</b> {format_text(answer)}</p>
<p><b>Scores:</b> {' | '.join(scores)}</p>
<p><b>Feedback:</b> {format_text(item.comment)}</p>
<p><b>Sample answer:</b></p>
<p class="sample">{format_text(item.sample_answer)}</p>
<p><b>Why it is better:</b> {format_text(item.why_better)}</p>"""


def create_pdf(html: str) -> bytes:
    """Lay out HTML on as many A4 pages as needed and return the PDF."""
    output = BytesIO()
    writer = pymupdf.DocumentWriter(output)
    story = pymupdf.Story(html, user_css=STYLES)
    content_area = PAGE + (MARGIN, MARGIN, -MARGIN, -MARGIN)
    has_more = True
    while has_more:
        page = writer.begin_page(PAGE)
        has_more, _ = story.place(content_area)
        story.draw(page)
        writer.end_page()
    writer.close()

    # Keep only the characters used, or the embedded fonts make the file several MB.
    with pymupdf.open(stream=output.getvalue(), filetype='pdf') as pdf:
        pdf.subset_fonts()
        return pdf.tobytes(garbage=4, deflate=True)


def build_report(
    company: str,
    job_title: str,
    difficulty: str,
    questions: list[str],
    answers: list[str],
    feedback: InterviewFeedback,
) -> bytes:
    """Return the full interview report as a PDF."""
    averages = average_scores(feedback.answers)
    criteria = [
        f'**{LABELS[name]} ({score}/5):** {getattr(feedback.criteria, name)}'
        for name, score in averages.items()
    ]
    items = sorted(feedback.answers, key=lambda item: item.question_number)
    sections = [
        format_question(question, answer, item)
        for question, answer, item in zip(questions, answers, items)
    ]
    return create_pdf(f"""
<h1>Interview report</h1>
<p><b>Role:</b> {format_text(job_title)} at {format_text(company)}<br>
<b>Question difficulty:</b> {format_text(difficulty)}<br>
<b>Overall score:</b> {overall_score(averages)} / 5</p>
<p>{format_text(feedback.summary)}</p>
<h2>Scores by criterion</h2>
{format_list(criteria)}
<h2>Strengths</h2>
{format_list(feedback.strengths)}
<h2>To improve</h2>
{format_list(feedback.improvements)}
<h2>Question by question</h2>
<p><i>{SAMPLE_NOTE}</i></p>
{''.join(sections)}""")
