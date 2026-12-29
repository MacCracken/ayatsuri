# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - Unreleased

### Added
- The repository, from `cyrius init`, on cyrius 6.7.24.
- The [plan](docs/development/plan.md), moved here from kiran and corrected in five places by what the probes found, and the [roadmap](docs/development/roadmap.md) to 1.0.0, with what each phase waits for in other projects.
- Ten [decisions](docs/adr/README.md) and six [notes](docs/architecture/README.md) on what the code has to respect.
- `scripts/probes`: the programs that answered the four questions of M0, with three second calculations. They are no part of the library.
- `scripts/gates.sh`: every check, on three targets. CI runs it.
