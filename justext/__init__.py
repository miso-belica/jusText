# -*- coding: utf-8 -*-

"""
Copyright (c) 2011 Jan Pomikalek

This software is licensed as described in the file LICENSE.rst.
"""

from __future__ import absolute_import

from importlib.metadata import PackageNotFoundError, version

from .utils import get_stoplists, get_stoplist
from .core import justext


try:
    __version__ = version("jusText")
except PackageNotFoundError:  # running from a checkout that is not installed
    __version__ = "unknown"
