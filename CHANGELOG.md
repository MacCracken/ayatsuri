# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - Unreleased

### Added
- **Bones** (`ayatsuri_bone`): names, parents and places, up to 128. The first error stays in the rig and names the bone.
- **Poses** (`ayatsuri_pose`, `ayatsuri_turn`, `ayatsuri_turn_about`, `ayatsuri_move`, `ayatsuri_size`): in f64, with exact right angles. Where a bone or a point goes (`ayatsuri_where`, `ayatsuri_follow`), and the matrices (`ayatsuri_matrix`,
  `ayatsuri_matrices`). At rest nothing moves, to the last bit ([ADR 0011](docs/adr/0011-rest-is-exact.md)).
- **soorat's joints** (`ayatsuri_joints`), from which it makes the matrices for drawing.
- **Movements** (`ayatsuri_clip`, `ayatsuri_key_move`, `ayatsuri_key_turn`, `ayatsuri_key_turn_about`, `ayatsuri_key_size`, `ayatsuri_key_pose`): keys with five easings (`ayatsuri_ease`), and the pose at any moment (`ayatsuri_at`). A movement is what a glTF file
  can hold, so a preview and a file don't differ ([ADR 0012](docs/adr/0012-a-movement-is-what-gltf-can-hold.md)). `ayatsuri_clip_for_soorat` hands it to soorat's player, which gives the same joints, bit for bit.
- Guides on [bones and poses](docs/guides/bones-and-a-pose.md) and on [movements](docs/guides/movements.md), and two examples: an [arm](docs/examples/arm.cyr) and a rider who [ducks](docs/examples/duck.cyr).
- The repository, from `cyrius init`, on cyrius 6.7.24.
- The [plan](docs/development/plan.md), moved here from kiran and corrected in five places by what the probes found, and the [roadmap](docs/development/roadmap.md) to 1.0.0, with what each phase waits for in other projects.
- Twelve [decisions](docs/adr/README.md) and seven [notes](docs/architecture/README.md) on what the code has to respect.
- `scripts/probes`: the programs that answered the four questions of M0, with three second calculations. They are no part of the library.
- `scripts/gates.sh`: every check, on three targets. CI runs it.
