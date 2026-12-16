from discovery import boolean_query, fetch
import pytest

def test_query():
    assert boolean_query(['wrist; hand','','pain']) == '("wrist"[Title/Abstract] OR "hand"[Title/Abstract]) AND ("pain"[Title/Abstract])'

def test_invalid_search():
    with pytest.raises(ValueError): fetch('',100)
