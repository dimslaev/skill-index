#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright 2026 Example
"""Module docstring, listed as a doc."""
import os  # noqa: F401

# narration that should be listed
URL = "http://example.com/#anchor"  # trailing comment listed
TAG = f"{URL}#frag # not a comment"
SQL = """
# inside a triple-quoted string
"""


def f(x):
    """Docstring with # hash."""
    # TODO: keep this
    # FIXME keep this
    return x  # type: ignore


class Empty(Exception):
    """A docstring that is the whole body stays."""


# The cache must stay warm because the vendor API rate-limits cold starts.

# commented_out = f(1)
