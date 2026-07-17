# Pytest configuration: ensures the backend package root is importable during test collection.
import sys
import os
import pytest

# Ensure the backend directory is in the python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
