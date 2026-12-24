"""
test_helpers.py
    Tests for the functions of the interface that need no window.
    Author: Bryan-Sowanna Ing
"""

import pytest

import helpers


@pytest.mark.parametrize(
    "amount, expected", [(0, "#FFFFFF"), (0.5, "#A6A080"), (1, "#4D4000")]
)
def test_mix_colors(amount, expected):
    """The color goes from the first one to the second one."""
    assert helpers.mix_colors("#FFFFFF", "#4D4000", amount) == expected
