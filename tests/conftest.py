"""Shared pytest fixtures. Tests must not call external APIs."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def sample_job_data():
    return {
        "job_title": "Junior Python Developer",
        "company": "Example Tech Pvt Ltd",
        "location": "Bengaluru, India",
        "employment_type": "Full-time",
        "experience_required": "0-2 years",
        "salary_range": "INR 6-9 LPA",
        "required_skills": ["Python", "SQL", "Git"],
        "preferred_skills": ["Streamlit", "Docker"],
        "responsibilities": ["Build Python services"],
        "education": "Bachelor's degree",
    }
