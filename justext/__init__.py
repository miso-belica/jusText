"""
Copyright (c) 2011 Jan Pomikalek

This software is licensed as described in the file LICENSE.rst.
"""

from importlib.metadata import PackageNotFoundError, version

from .core import justext
from .utils import get_stoplist, get_stoplists

try:
    __version__ = version("jusText")
except PackageNotFoundError:  # running from a checkout that is not installed
    __version__ = "unknown"
