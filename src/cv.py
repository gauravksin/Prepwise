import pymupdf

MAX_CV_CHARS = 20_000  # Far longer than a typical CV


class PasswordProtectedError(Exception):
    """Raised when a PDF needs a password to open."""


def extract_cv_text(cv_bytes: bytes) -> str:
    """Return the text from every page of a PDF."""
    with pymupdf.open(stream=cv_bytes, filetype='pdf') as doc:
        if doc.needs_pass:
            raise PasswordProtectedError
        return '\n'.join(page.get_text() for page in doc).strip()
