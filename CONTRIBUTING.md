# Contributing

Issues and pull requests are welcome.

- Keep the tool dependency-free (standard library only).
- Add a test for every new check in `tests/test_validator.py`.
- Run `python -m unittest discover -s tests -v` before submitting.
- New checks should default to `warning` unless they reliably break skill
  loading, in which case use `error` and explain why in the pull request.
