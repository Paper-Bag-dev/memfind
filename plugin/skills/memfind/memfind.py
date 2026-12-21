#!/usr/bin/env python3
"""Runs the memfind code bundled with this plugin, so nothing needs to be set up."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "lib"))
from memfind.cli import main  # noqa: E402

sys.exit(main())
