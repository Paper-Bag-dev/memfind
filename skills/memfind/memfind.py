#!/usr/bin/env python3
"""Runs the memfind bundled with this plugin/skill, so no pip install is needed."""
import os, sys

root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
sys.path.insert(0, root)
from memfind.cli import main  # noqa: E402

sys.exit(main())
