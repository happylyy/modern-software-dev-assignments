import os
import pytest

from ..app.services.extract import extract_action_items, extract_action_items_llm


def test_extract_bullets_and_checkboxes():
    text = """
    Notes from meeting:
    - [ ] Set up database
    * implement API extract endpoint
    1. Write tests
    Some narrative sentence.
    """.strip()

    items = extract_action_items(text)
    assert "Set up database" in items
    assert "implement API extract endpoint" in items
    assert "Write tests" in items


def test_extract_action_items_llm_bullets():
    text = """
    - [ ] Finish the report
    * Call the client
    1. Schedule a meeting
    """.strip()

    items = extract_action_items_llm(text)
    assert items == ["Finish the report", "Call the client", "Schedule a meeting"]


def test_extract_action_items_llm_keywords():
    text = """
    todo: Update the documentation
    action: Fix the login bug
    next: Deploy the application
    """.strip()

    items = extract_action_items_llm(text)
    assert items == ["Update the documentation", "Fix the login bug", "Deploy the application"]
