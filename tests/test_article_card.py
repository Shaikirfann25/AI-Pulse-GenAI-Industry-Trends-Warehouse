from datetime import datetime, timezone
from unittest.mock import patch

import pandas as pd

from dashboard.components.article_card import (
    render_article_card,
    render_compact_article_row,
)


def _sample_row(**overrides) -> pd.Series:
    data = {
        "title": "Test AI Breakthrough",
        "source": "TechCrunch",
        "description": "A short summary of the article.",
        "url": "https://example.com/article",
        "published_at": datetime.now(timezone.utc),
        "intelligence_score": 45,
        "score_category": "Normal",
        "keywords_found": "",
    }
    data.update(overrides)
    return pd.Series(data)


def _assert_valid_markdown_html(markup: str) -> None:
    lines = markup.splitlines()
    assert lines, "Expected non-empty HTML markup"
    for line in lines:
        assert line.strip() != "", "Blank line breaks CommonMark HTML blocks"
        assert not line.startswith("    "), (
            f"4+ space indentation turns HTML into a Markdown code block: {line!r}"
        )


def test_compact_row_without_rank_has_no_blank_or_indented_lines():
    with patch("dashboard.components.article_card.st.markdown") as mock_md:
        render_compact_article_row(_sample_row(), rank=0)

    mock_md.assert_called_once()
    markup = mock_md.call_args.args[0]
    assert mock_md.call_args.kwargs.get("unsafe_allow_html") is True
    _assert_valid_markdown_html(markup)
    assert 'class="badge badge-normal"' in markup
    assert 'href="https://example.com/article"' in markup


def test_compact_row_with_rank_renders_rank_number():
    with patch("dashboard.components.article_card.st.markdown") as mock_md:
        render_compact_article_row(_sample_row(score_category="Trending", intelligence_score=65), rank=1)

    markup = mock_md.call_args.args[0]
    _assert_valid_markdown_html(markup)
    assert "#1" in markup
    assert 'class="badge badge-trend"' in markup


def test_article_card_without_keywords_has_no_blank_or_indented_lines():
    with patch("dashboard.components.article_card.st.markdown") as mock_md:
        render_article_card(_sample_row(keywords_found=""))

    mock_md.assert_called_once()
    markup = mock_md.call_args.args[0]
    assert mock_md.call_args.kwargs.get("unsafe_allow_html") is True
    _assert_valid_markdown_html(markup)
    assert 'class="article-card"' in markup


def test_article_card_escapes_html_and_sanitizes_urls():
    xss_row = _sample_row(
        title='Breaking\n\n<script>alert(1)</script>',
        source='Evil <b>Source</b>',
        description='Line 1\n\n<img src=x onerror=alert(1)>',
        url='javascript:alert(1)',
        keywords_found='openai, <script>',
    )
    with patch("dashboard.components.article_card.st.markdown") as mock_md:
        render_article_card(xss_row)
    full_markup = mock_md.call_args.args[0]
    _assert_valid_markdown_html(full_markup)
    assert "<script>" not in full_markup
    assert "&lt;script&gt;" in full_markup
    assert "<img " not in full_markup
    assert "javascript:" not in full_markup
    assert 'href="#"' in full_markup

    with patch("dashboard.components.article_card.st.markdown") as mock_md:
        render_compact_article_row(xss_row, rank=0)
    compact_markup = mock_md.call_args.args[0]
    _assert_valid_markdown_html(compact_markup)
    assert "<script>" not in compact_markup
    assert "javascript:" not in compact_markup
    assert 'href="#"' in compact_markup
