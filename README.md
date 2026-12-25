# VideoPad

A DIY video-editing control surface with the layout of the DaVinci Resolve Speed Editor: 44 keys, a weighted jog wheel and
per-key RGB, built around a Raspberry Pi Pico 2. It is meant to run either as a Resolve-native device or as a remappable
USB keyboard.

**Status (2026-12-25):** PCB and case designed and checked offline; nothing built yet; no firmware yet.

| Where | What |
|---|---|
| `docs/spec.md` | Specification: layout, pinout, USB protocol, modes, milestones |
| `docs/bom.md`, `docs/ordering.md` | Parts list and how to order |
| `docs/handover.md` | Current state and next step |
| `hardware/v2-2layers/pcb/` | The board to order (2 layers), with fab files and `tools/verify.sh` |
| `hardware/v1-4layers/pcb/` | Earlier 4-layer variant |
| `hardware/v1-4layers/case/` | Printed case for both boards |

Not affiliated with Blackmagic Design. "DaVinci Resolve" and "Speed Editor" are its trademarks, used here only to describe
compatibility.

## Licence

Hardware and documentation: [CERN-OHL-S-2.0](LICENSE) (CERN Open Hardware Licence, strongly reciprocal). The switch and keycap
models in `hardware/v1-4layers/case/assembly/models/` are third-party, under the MIT licences stored beside them. The planned
firmware will be AGPL-3.0 (see `docs/spec.md` §11).
