import pytest

from webob import cookies


def setup_module(module):
    cookies._should_raise = False


def teardown_module(module):
    cookies._should_raise = False


def test_invalid_cookie_space():
    with pytest.warns(RuntimeWarning, match="ValueError") as record:
        cookies._value_quote(b"hello world")

    assert len(record) == 1
