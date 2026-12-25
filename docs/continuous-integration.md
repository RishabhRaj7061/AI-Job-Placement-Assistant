# Continuous integration

The Tests workflow runs on pushes to `main` and on pull requests. It installs `requirements.txt` plus pytest on Python 3.12 and runs the full suite, so a red check means a change broke existing behaviour.
