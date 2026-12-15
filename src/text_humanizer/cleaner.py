"""Text cleaning utilities to remove Markdown and other formatting."""

import re


class TextCleaner:
    """Clean text by removing Markdown syntax and other formatting."""

    def __init__(self):
        self.patterns = [
            (r'```[\s\S]*?```', ''),
            (r'`([^`]*)`', r'\1'),
            # Headings only at the start of a line; avoids mangling "C#".
            (r'^[ \t]*#{1,6}\s+', '', re.MULTILINE),
            (r'\*\*([^\*]+)\*\*', r'\1'),
            (r'\*([^\*]+)\*', r'\1'),
            # Respect word boundaries so snake_case (and URLs) survive.
            (r'(?<!\w)__([^_\n]+?)__(?!\w)', r'\1'),
            (r'(?<!\w)_([^_\n]+?)_(?!\w)', r'\1'),
            (r'\[([^\]]+)\]\([^\)]+\)', r'\1'),
            (r'!\[([^\]]*)\]\([^\)]+\)', ''),
            (r'^>\s+', '', re.MULTILINE),
            (r'^\s*[-*+]\s+', '', re.MULTILINE),
            (r'^\s*\d+\.\s+', '', re.MULTILINE),
            (r'^[ \t]*-{3,}[ \t]*$', '', re.MULTILINE),
            (r'\|', ''),
        ]

    def clean(self, text: str) -> str:
        """
        Remove Markdown syntax and return clean text.

        Args:
            text: Raw text with potential Markdown formatting

        Returns:
            Cleaned text with Markdown removed
        """
        cleaned = text

        # Protect bare URLs so emphasis/markup rules cannot rewrite them.
        urls = {}

        def stash_url(match):
            token = f"\x00URL{len(urls)}\x00"
            urls[token] = match.group(0)
            return token

        cleaned = re.sub(r'https?://[^\s<>"\'()]+', stash_url, cleaned)

        for pattern, replacement, *flags in self.patterns:
            flag = flags[0] if flags else 0
            cleaned = re.sub(pattern, replacement, cleaned, flags=flag)

        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
        cleaned = re.sub(r' {2,}', ' ', cleaned)

        for token, url in urls.items():
            cleaned = cleaned.replace(token, url)

        return cleaned.strip()
