# Contributing

1. Create a branch from `main`: `git switch -c feat/short-description`.
2. Install and test:

   ```bash
   pip install -r requirements-dev.txt
   python -m pytest tests -q
   ```

3. Open a pull request. It is merged once the CI/CD checks pass.

Releases are tagged `vMAJOR.MINOR.PATCH` and recorded in
[CHANGELOG.md](CHANGELOG.md).
