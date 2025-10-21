#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test script to verify xi-smooth installation."""

import sys
import tempfile
import os

# Fix encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

print("=" * 60)
print("XI-Smooth Installation Test")
print("=" * 60)

# Test 1: Import package
print("\n[1/6] Testing package import...")
try:
    import xismooth
    print(f"✓ Package imported successfully (version {xismooth.__version__})")
except ImportError as e:
    print(f"✗ Failed to import package: {e}")
    sys.exit(1)

# Test 2: Import submodules
print("\n[2/6] Testing submodule imports...")
try:
    from xismooth.io import arpa
    from xismooth.utils import helpers
    print("✓ All implemented submodules imported")
    print(f"  - arpa functions: {', '.join([x for x in dir(arpa) if not x.startswith('_') and callable(getattr(arpa, x))])}")
    print(f"  - helpers functions: {', '.join([x for x in dir(helpers) if not x.startswith('_') and callable(getattr(helpers, x))])}")
except ImportError as e:
    print(f"✗ Failed to import submodules: {e}")
    sys.exit(1)

# Test 3: Test helpers module
print("\n[3/6] Testing helpers functions...")
try:
    # Test formatted_span
    result = helpers.formatted_span(3661)  # 1 hour, 1 minute, 1 second
    assert "01:01:01" in result, f"Expected time format, got: {result}"
    print(f"✓ formatted_span(3661) = '{result}'")
    
    # Test open_infile with stdin
    with helpers.open_infile("-") as f:
        assert f.name == "<stdin>", "Expected stdin"
    print("✓ open_infile('-') returns stdin")
    
    # Test open_outfile with temp file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
        tmp_name = tmp.name
    
    with helpers.open_outfile(tmp_name) as f:
        f.write("test\n")
    
    with open(tmp_name) as f:
        content = f.read()
    assert content == "test\n", "File write/read failed"
    os.unlink(tmp_name)
    print("✓ open_outfile() works correctly")
    
except Exception as e:
    print(f"✗ Helpers test failed: {e}")
    sys.exit(1)

# Test 4: Test ARPA module with mock data
print("\n[4/6] Testing ARPA module with sample data...")
try:
    # Create a minimal ARPA format LM
    # Note: ARPA format is: prob \t word \t backoff (backoff optional for highest order)
    arpa_content = """\\data\\
ngram 1=4
ngram 2=2

\\1-grams:
-1.0000	<s>	-0.3010
-1.5000	<unk>	0.0000
-2.0000	hello	-0.3010
-2.5000	world	0.0000

\\2-grams:
-0.5000	<s> hello
-0.6000	hello world

\\end\\
"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.arpa') as tmp:
        tmp.write(arpa_content)
        tmp_arpa = tmp.name
    
    # Test load_lm
    lm = arpa.load_lm(tmp_arpa)
    print(f"✓ load_lm() loaded {len(lm)} n-gram orders")
    
    # Test query_prob
    if lm:
        # Query a unigram
        prob = arpa.query_prob(["hello"], lm)
        print(f"✓ query_prob(['hello']) = {prob}")
        
        # Query a bigram  
        prob = arpa.query_prob(["hello", "world"], lm)
        print(f"✓ query_prob(['hello', 'world']) = {prob}")
    
    os.unlink(tmp_arpa)
    
except Exception as e:
    print(f"✗ ARPA test failed: {e}")
    import traceback
    traceback.print_exc()
    if 'tmp_arpa' in locals():
        try:
            os.unlink(tmp_arpa)
        except:
            pass
    sys.exit(1)

# Test 5: Check dependencies
print("\n[5/6] Checking optional dependencies...")
try:
    import numpy as np
    print(f"✓ NumPy {np.__version__} available")
except ImportError:
    print("⚠ NumPy not installed (required for training)")

try:
    import scipy
    print(f"✓ SciPy {scipy.__version__} available")
except ImportError:
    print("⚠ SciPy not installed (optional, for optimization)")

# Test 6: Check C++ tools
print("\n[6/6] Checking C++ build...")
# Look for bin directory in parent directory (repo root)
repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bin_dir = os.path.join(repo_root, "bin")
if os.path.exists(bin_dir):
    binaries = [f for f in os.listdir(bin_dir) if not f.endswith('.dll')]
    if binaries:
        print(f"✓ Found {len(binaries)} compiled binaries:")
        for binary in binaries:
            print(f"  - {binary}")
    else:
        print("⚠ No compiled binaries found in bin/")
else:
    print("⚠ bin/ directory not found - C++ tools not compiled")
    print("  Run 'make' to build C++ counting tools")

# Summary
print("\n" + "=" * 60)
print("✓ All tests passed! XI-Smooth is correctly installed.")
print("=" * 60)
print("\nNext steps:")
print("  1. Run 'make' to compile C++ counting tools (requires g++)")
print("  2. See docs/usage.md for usage examples")
print("  3. Run 'python scripts/query_lm.py --help' to test CLI")
print()
