"""Utility helper functions for NewLM."""

import sys


def open_infile(f, mode="r"):
    """
    Open a file for input, or use stdin if filename is '-'.
    
    Args:
        f: Filename or '-' for stdin
        mode: File open mode (default: 'r')
        
    Returns:
        File object
    """
    return open(f, mode) if f != "-" else sys.stdin


def open_outfile(f, mode="w"):
    """
    Open a file for output, or use stdout if filename is '-'.
    
    Args:
        f: Filename or '-' for stdout
        mode: File open mode (default: 'w')
        
    Returns:
        File object
    """
    return open(f, mode) if f != "-" else sys.stdout


def formatted_span(span):
    """
    Format a time span in seconds to human-readable format.
    
    Args:
        span: Time span in seconds (float)
        
    Returns:
        Formatted string like "DD-HH:MM:SS.ssss"
    """
    total = int(span)
    sec_frac = span - total
    days = total // (3600 * 24)
    total %= (3600 * 24)
    hr = total // 3600
    total %= 3600
    mn = total // 60
    sc = (total % 60) + sec_frac
    
    if days:
        return "%d-%02d:%02d:%02.4g" % (days, hr, mn, sc)
    else:
        return "%02d:%02d:%02.4g" % (hr, mn, sc)
