#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright 2026 Example
import os  # noqa: F401

URL = "http://example.com/#anchor"
TAG = f"{URL}#frag # not a comment"
SQL = """
# inside a triple-quoted string
"""


def f(x):
    """Return x unchanged."""
    # TODO: keep this. FIXME: keep this.
    return x  # type: ignore


class Empty(Exception):
    """A docstring that is the whole body stays."""


# Keep the cache warm: the vendor API rate-limits cold starts.
