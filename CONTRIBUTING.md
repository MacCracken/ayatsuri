# Contributing to ayatsuri

## Setup

```sh
git clone https://github.com/MacCracken/ayatsuri.git
cd ayatsuri
# The toolchain, at the version that cyrius.cyml pins
curl -sSf https://raw.githubusercontent.com/MacCracken/cyrius/main/scripts/install.sh | CYRIUS_VERSION=6.7.24 sh
cyrius deps
cyrius test
```

## Pull requests

1. Fork, and branch from `main`.
2. One logical change per commit.
3. New functions come with tests, and repairs with a test that failed before.
4. Run `bash scripts/gates.sh`.
5. Say in the CHANGELOG what changed for users. A change to a pose or to the bytes of a file is one.

## Rules of the code

- Public names start with `ayatsuri_`, `Ayatsuri` or `AYATSURI_`, internal ones with `_`.
- The same input gives the same bits on every target: [ADR 0008](docs/adr/0008-same-bytes-and-one-ulp.md).
- An expected value in a test comes from a formula, a cited source or the second calculation, never from a run of ayatsuri.
- An operation that can't be done returns an error and changes nothing.

## License

By contributing, you agree that your contributions are licensed under GPL-3.0-only (see [LICENSE](LICENSE)).
