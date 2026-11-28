#!/usr/bin/env python3
"""Installed Resident B original compiler read-only audit launcher.

Requires an independently attested installed zog.image_build package. In
isolated mode the script directory is not added to sys.path; never load an
untrusted checkout-local helper or rewrite PYTHONPATH.
"""
from zog.image_build.resident_b_compiler_provenance_trace import main

if __name__ == "__main__":
    main()
