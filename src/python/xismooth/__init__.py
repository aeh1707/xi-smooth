"""
NewLM: Parametric Language Model Smoothing Toolkit

A comprehensive toolkit for training n-gram language models with advanced
parametric smoothing techniques supporting fractional counts.
"""

__version__ = "1.0.0"
__author__ = "Mohammed Mediani"

# Import only what's currently implemented
from .io import arpa
from .utils import helpers

__all__ = [
    'arpa',
    'helpers'
]

# Future imports (when refactoring is complete):
# from .core import counts, smoothing, probabilities, backoff
# from .association import measures
