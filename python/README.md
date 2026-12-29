# erdi-lrf — Python Driver, ROS 2 / Gazebo / KiCad Generator & MCP Server

<!-- mcp-name: io.github.ErdiTech/laser-rangefinder-mcp -->

Open-source Python driver, CLI, digital-twin CAD/simulation generator, and Model Context Protocol (MCP) server for **ERDI 905 nm and 1535 nm Class 1 eye-safe laser rangefinder modules**.

- **Hardware Catalogue (59 OEM Models, Free Worldwide DHL Express):** <https://www.erdilrf.com/models/>
- **Interactive ROS 2, Gazebo Harmonic URDF, ArduPilot & KiCad v8 Studio:** <https://www.erdilrf.com/tools/integration-studio/>
- **180+ Competitor Part-Number Cross-Reference Hub (9 Languages):** <https://www.erdilrf.com/cross-reference/>
- **Beer-Lambert Atmospheric Extinction & 10% Albedo Range Simulator:** <https://www.erdilrf.com/tools/link-budget-calculator/>
- **Zero-Install Remote Streamable-HTTP MCP Server:** `https://www.erdilrf.com/mcp`
- **A2A Protocol v1.0 Agent Card:** <https://www.erdilrf.com/.well-known/agent-card.json>

## Quick Start (Hardware UART + Digital-Twin CLI)

```bash
pip install -U erdi-lrf

# 1. Hardware wire-protocol & UART measurement
erdi-lrf models
erdi-lrf --port COM3 --model LRF3000A1 measure
erdi-lrf --port /dev/ttyUSB0 --model LRF200H stream --count 20

# 2. Digital-twin ROS 2 + Gazebo Harmonic URDF & KiCad v8 schematic generation
erdi-lrf urdf --model LRF200H > erdi_lrf200h.urdf.xacro
erdi-lrf kicad --model LRF200H > ERDI_LRF200H.kicad_sym

# 3. Live competitor BOM replacement & Beer-Lambert 10%-albedo link-budget solver
erdi-lrf match "SF30" --qty 50
erdi-lrf link-budget --range-m 800 --visibility-km 5 --albedo 0.10
```

## AI Agent & MCP Server Setup (Claude Code / Cursor / Windsurf)

Connect immediately via our **Zero-Install Remote Streamable-HTTP MCP Server** (`https://www.erdilrf.com/mcp`) or run locally via `uvx` / `pip`:

```json
{
  "mcpServers": {
    "erdi-laser-rangefinder-remote": {
      "type": "http",
      "url": "https://www.erdilrf.com/mcp"
    },
    "erdi-laser-rangefinder-local": {
      "command": "uvx",
      "args": ["--from", "erdi-lrf", "erdi-lrf-mcp"]
    }
  }
}
```

Full documentation, golden-frame protocol tables and ROS 2 / Arduino drivers are in the repository root: <https://github.com/ErdiTech/erdi-lrf-drivers>.
