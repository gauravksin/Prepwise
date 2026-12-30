import re
from functools import partial
from typing import Annotated

from pydantic import AfterValidator

from src.privacy import LINK_PATTERN


def escape_tags(text: str) -> str:
    """Stop untrusted text from opening or closing the tags used in prompts."""
    return text.replace('<', '&lt;').replace('>', '&gt;')


def remove_links(text: str) -> str:
    """Stop LLM text from loading images or creating links when shown as Markdown."""
    text = LINK_PATTERN.sub('[link removed]', text)
    # A space here breaks Markdown links and images, including hidden or unusual URLs.
    text = text.replace('](', '] (').replace(']:', '] :')
    # A space after "<" stops the text being read as an HTML tag.
    return re.sub(r'<(?=[a-zA-Z/!?])', '< ', text)


def shorten(text: str, limit: int) -> str:
    """Cut text that is over the limit, and show that it was cut."""
    return text if len(text) <= limit else text[:limit].rstrip() + '…'


# Use these instead of str for any LLM text that is displayed or added to the report.
# The prompts ask for shorter text than this, so normal replies are rarely cut.
SafeText = Annotated[str, AfterValidator(remove_links)]
QuestionText = Annotated[SafeText, AfterValidator(partial(shorten, limit=500))]
FeedbackText = Annotated[SafeText, AfterValidator(partial(shorten, limit=1_000))]
