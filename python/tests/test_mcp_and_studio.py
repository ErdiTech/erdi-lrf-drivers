"""Tests for erdi-lrf 0.3.0 MCP server, CLI digital-twin generators, and version sync."""
from __future__ import annotations

import json
from pathlib import Path

import erdi_lrf
from erdi_lrf.cli import main
from erdi_lrf.mcp_server import (
    generate_kicad_symbol,
    generate_urdf_xacro,
    handle_rpc,
    simulate_link_budget,
)


def test_version_matches_pyproject():
    toml = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{erdi_lrf.__version__}"' in toml
    assert erdi_lrf.__version__ == "0.3.0"


def test_mcp_initialize_and_tools_list():
    init = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}})
    assert init is not None
    assert init["result"]["protocolVersion"] == "2025-03-26"
    tl = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert tl is not None
    names = {t["name"] for t in tl["result"]["tools"]}
    assert {
        "search_laser_rangefinder_catalog",
        "match_erdi_oem_replacement_and_live_price",
        "simulate_beer_lambert_field_range",
        "generate_robotics_digital_twin_and_driver",
    } <= names


def test_mcp_offline_match_and_digital_twin():
    call1 = handle_rpc(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "match_erdi_oem_replacement_and_live_price", "arguments": {"competitor_or_keyword": "SF30", "quantity": 50}},
        },
        offline=True,
    )
    payload = json.loads(call1["result"]["content"][0]["text"])
    assert any(m["sku"] == "LRF200H" for m in payload["matches"])

    call2 = handle_rpc(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "generate_robotics_digital_twin_and_driver", "arguments": {"sku": "LRF0305C"}},
        },
        offline=True,
    )
    twin = json.loads(call2["result"]["content"][0]["text"])
    assert twin["sku"] == "LRF0305C"
    assert "gpu_lidar" in twin["ros2_gazebo_urdf_xacro"]
    assert "(kicad_symbol_lib" in twin["kicad_v8_symbol"]


def test_cli_urdf_kicad_and_link_budget(capsys):
    assert main(["urdf", "--model", "LRF200H"]) == 0
    urdf_out = capsys.readouterr().out
    assert 'sensor name="erdi_lrf200h_sensor" type="gpu_lidar"' in urdf_out

    assert main(["kicad", "--model", "LRF50H"]) == 0
    kicad_out = capsys.readouterr().out
    assert '(symbol "ERDI:LRF50H"' in kicad_out

    assert main(["link-budget", "--range-m", "600", "--visibility-km", "5", "--albedo", "0.1"]) == 0
    lb = json.loads(capsys.readouterr().out)
    assert lb["required_range_m"] == 600.0
    assert len(lb["recommended_modules"]) >= 1
