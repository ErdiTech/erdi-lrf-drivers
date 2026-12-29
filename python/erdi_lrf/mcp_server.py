"""Model Context Protocol (MCP) Server & Digital-Twin Generators for ERDI Laser Rangefinders.

Exposes live + offline 905 nm & 1535 nm Class 1 module matching, competitor BOM cross-reference,
Beer-Lambert two-way atmospheric extinction physics, and ROS 2 / Gazebo Harmonic URDF, ArduPilot
and KiCad v8 schematic symbol generation over standard MCP JSON-RPC 2.0 (stdio).

Zero third-party dependencies required beyond the Python standard library.
Remote Streamable-HTTP endpoint (zero install): https://www.erdilrf.com/mcp
Interactive web workbench: https://www.erdilrf.com/tools/integration-studio/
"""
from __future__ import annotations

import json
import math
import sys
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from . import __version__

LIVE_MATCH_API = "https://www.erdilrf.com/wp-json/erdi/v1/match"
STUDIO_URL = "https://www.erdilrf.com/tools/integration-studio/"
XREF_URL = "https://www.erdilrf.com/cross-reference/"
CALC_URL = "https://www.erdilrf.com/tools/link-budget-calculator/"

# Compact embedded anchor catalog for 100% deterministic offline operation & CI testing
OFFLINE_SKUS: Dict[str, Dict[str, Any]] = {
    "LRF50H": {"wl": 905, "min_m": 0.05, "max_m": 50, "mass_g": 5.5, "dims_mm": [22, 16, 11], "div_mrad": 3.0, "rate_hz": 1000, "baud": 460800, "bus": "UART 3.3V TTL", "unit_usd": 120, "vol_usd": 60, "comp": "garmin lidar-lite v3hp v4 leddarone vl53l1x"},
    "LRF100H": {"wl": 905, "min_m": 0.1, "max_m": 100, "mass_g": 8.0, "dims_mm": [26, 18, 13], "div_mrad": 2.5, "rate_hz": 1000, "baud": 460800, "bus": "UART 3.3V TTL", "unit_usd": 160, "vol_usd": 80, "comp": "lightware lw20 sf20 teraranger evo 60m tf02"},
    "LRF200H": {"wl": 905, "min_m": 0.2, "max_m": 200, "mass_g": 20.0, "dims_mm": [33, 34, 18], "div_mrad": 2.5, "rate_hz": 20000, "baud": 460800, "bus": "UART 3.3V TTL / I2C (0x33)", "unit_usd": 250, "vol_usd": 100, "comp": "lightware sf30 sf30/d sf11 benewake tf03"},
    "LRF600H": {"wl": 905, "min_m": 0.2, "max_m": 600, "mass_g": 32.0, "dims_mm": [42, 35, 21], "div_mrad": 2.0, "rate_hz": 1000, "baud": 460800, "bus": "UART / RS-485", "unit_usd": 350, "vol_usd": 200, "comp": "lightware grf-250 grf-500 dimetix dpe dls sick dme"},
    "SPD1200N2": {"wl": 905, "min_m": 0.2, "max_m": 1200, "mass_g": 5.0, "dims_mm": [21.3, 14.7, 7.2], "div_mrad": 4.0, "rate_hz": 15, "baud": 115200, "bus": "UART-TTL", "unit_usd": 90, "vol_usd": 35, "comp": "micro uav gimbal thermal monocular 905nm 1200m"},
    "LRF1200A1": {"wl": 905, "min_m": 3.0, "max_m": 1200, "mass_g": 11.0, "dims_mm": [28, 22, 15], "div_mrad": 1.8, "rate_hz": 10, "baud": 115200, "bus": "UART 3.3V TTL", "unit_usd": 90, "vol_usd": 55, "comp": "1200m gimbal riflescope rangefinder"},
    "LRF3000A1": {"wl": 905, "min_m": 5.0, "max_m": 3000, "mass_g": 26.0, "dims_mm": [38, 30, 20], "div_mrad": 1.2, "rate_hz": 5, "baud": 115200, "bus": "UART 3.3V TTL", "unit_usd": 220, "vol_usd": 140, "comp": "905nm 3km long range survey"},
    "LRF0305C": {"wl": 1535, "min_m": 10.0, "max_m": 3000, "mass_g": 14.0, "dims_mm": [27, 25, 15.5], "div_mrad": 0.6, "rate_hz": 10, "baud": 115200, "bus": "UART 3.3V TTL", "unit_usd": 500, "vol_usd": 300, "comp": "jenoptik dlem 20 vectronix lrf 3km 1535nm eye-safe"},
    "LRF0310C": {"wl": 1535, "min_m": 10.0, "max_m": 3000, "mass_g": 31.0, "dims_mm": [36, 32, 20], "div_mrad": 0.5, "rate_hz": 10, "baud": 115200, "bus": "UART / RS-422", "unit_usd": 650, "vol_usd": 450, "comp": "jenoptik dlem 20 noptel 1535nm gimbal"},
    "LRF0612C": {"wl": 1535, "min_m": 15.0, "max_m": 6000, "mass_g": 65.0, "dims_mm": [54, 44, 28], "div_mrad": 0.4, "rate_hz": 10, "baud": 115200, "bus": "RS-422 / UART", "unit_usd": 1200, "vol_usd": 850, "comp": "jenoptik dlem 30 dlem 45 vectronix 6km eoir turret"},
}


def kruse_sigma_per_km(wavelength_nm: float, visibility_km: float) -> float:
    v = max(0.5, float(visibility_km))
    q = 1.6 if v > 50 else (1.3 if v > 6 else (0.16 * v + 0.34))
    return (3.912 / v) * ((550.0 / float(wavelength_nm)) ** q)


def simulate_link_budget(
    required_range_m: float = 800.0,
    wavelength_nm: int = 0,
    visibility_km: float = 10.0,
    target_albedo: float = 0.10,
    target_size_m: float = 0.35,
) -> Dict[str, Any]:
    albedo = max(0.03, min(0.95, float(target_albedo)))
    sz = max(0.05, float(target_size_m))
    recs: List[Dict[str, Any]] = []
    for sku, s in OFFLINE_SKUS.items():
        if wavelength_nm in (905, 1535) and s["wl"] != wavelength_nm:
            continue
        rn = s["max_m"] / 1000.0
        ref_rho = 0.30 if s["max_m"] >= 1000 else 0.75
        rhs = (ref_rho / max(1e-6, rn * rn)) * math.exp(-2.0 * kruse_sigma_per_km(s["wl"], 20.0) * rn)
        sn = kruse_sigma_per_km(s["wl"], visibility_km)
        lo, hi = 0.005, rn * 1.6
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            spot_m = max(0.05, mid * float(s["div_mrad"]))
            fill = min(1.0, (sz * sz) / (spot_m * spot_m))
            if ((albedo * fill) / (mid * mid)) * math.exp(-2.0 * sn * mid) >= rhs:
                lo = mid
            else:
                hi = mid
        eff_m = int(round(lo * 1000.0))
        if eff_m >= required_range_m * 1.15:
            recs.append({
                "sku": sku,
                "wavelength_nm": s["wl"],
                "nominal_range_m": s["max_m"],
                "effective_reach_m": eff_m,
                "mass_g": s["mass_g"],
                "unit_price_usd": s["unit_usd"],
                "fast_pi_checkout": f"https://www.erdilrf.com/checkout/?sku={sku}&qty=1",
                "studio_url": f"{STUDIO_URL}?sku={sku}",
            })
    recs.sort(key=lambda r: r["unit_price_usd"])
    return {
        "required_range_m": required_range_m,
        "visibility_km": visibility_km,
        "target_albedo": albedo,
        "target_size_m": sz,
        "recommended_modules": recs[:5],
        "web_simulator_url": CALC_URL,
    }


def match_catalog(
    query: str = "",
    quantity: int = 1,
    wavelength_nm: int = 0,
    min_range_m: float = 0.0,
    max_weight_g: float = 0.0,
    offline: bool = False,
) -> Dict[str, Any]:
    qty = max(1, int(quantity))
    if not offline:
        params: Dict[str, str] = {"qty": str(qty)}
        if query:
            params["q"] = query
        if wavelength_nm in (905, 1535):
            params["wavelength"] = str(wavelength_nm)
        if min_range_m > 0:
            params["range_m"] = str(min_range_m)
        try:
            req = urllib.request.Request(
                f"{LIVE_MATCH_API}?{urllib.parse.urlencode(params)}",
                headers={"User-Agent": f"erdi-lrf-python/{__version__}"},
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if max_weight_g > 0 and "matches" in data:
                    data["matches"] = [m for m in data["matches"] if float(m.get("mass_g") or 0) <= max_weight_g]
                return data
        except Exception:
            pass

    q = query.strip().lower()
    hits = []
    for sku, s in OFFLINE_SKUS.items():
        if wavelength_nm in (905, 1535) and s["wl"] != wavelength_nm:
            continue
        if min_range_m > 0 and s["max_m"] < min_range_m:
            continue
        if max_weight_g > 0 and s["mass_g"] > max_weight_g:
            continue
        blob = f"{sku} {s['wl']}nm {s['bus']} {s['comp']}".lower()
        if q and not any(tok in blob for tok in q.split()):
            continue
        unit_p = s["vol_usd"] if qty >= 50 else s["unit_usd"]
        hits.append({
            "sku": sku,
            "wavelength_nm": s["wl"],
            "max_range_m": s["max_m"],
            "mass_g": s["mass_g"],
            "interface": s["bus"],
            "price_at_qty_usd": unit_p,
            "requested_qty": qty,
            "integration_studio": f"{STUDIO_URL}?sku={sku}",
            "fast_pi_checkout": f"https://www.erdilrf.com/checkout/?sku={sku}&qty={min(99, qty)}",
        })
    return {
        "seller": "ERDI TECH LTD (ERDI LASER)",
        "mode": "offline_fallback",
        "cross_reference_hub": XREF_URL,
        "count": len(hits),
        "matches": hits,
    }


def generate_urdf_xacro(sku: str) -> str:
    key = sku.strip().upper()
    s = OFFLINE_SKUS.get(key, OFFLINE_SKUS["LRF200H"])
    slug = key.lower()
    L, W, H = s["dims_mm"]
    kg = s["mass_g"] / 1000.0
    fov = round(s["div_mrad"] / 1000.0, 5)
    ixx = f"{(kg * (W * W + H * H) / 12000000.0):.3e}"
    std = "0.35" if s["wl"] == 1535 else "0.05"
    return (
        f'<?xml version="1.0"?>\n'
        f'<!-- ERDI {key} ({s["wl"]}nm, {s["max_m"]}m) ROS 2 URDF/Xacro + Gazebo Harmonic Digital Twin -->\n'
        f'<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="erdi_{slug}">\n'
        f'  <link name="erdi_{slug}_optical_frame">\n'
        f'    <inertial>\n      <mass value="{kg:.4f}"/>\n'
        f'      <inertia ixx="{ixx}" ixy="0" ixz="0" iyy="{ixx}" iyz="0" izz="{ixx}"/>\n    </inertial>\n'
        f'    <visual><geometry><box size="{L/1000:.4f} {W/1000:.4f} {H/1000:.4f}"/></geometry></visual>\n'
        f'  </link>\n'
        f'  <gazebo reference="erdi_{slug}_optical_frame">\n'
        f'    <sensor name="erdi_{slug}_sensor" type="gpu_lidar">\n'
        f'      <update_rate>{s["rate_hz"]}</update_rate>\n      <always_on>true</always_on>\n'
        f'      <lidar>\n        <scan><horizontal><samples>1</samples><resolution>1</resolution>'
        f'<min_angle>-{fov}</min_angle><max_angle>{fov}</max_angle></horizontal></scan>\n'
        f'        <range><min>{s["min_m"]}</min><max>{s["max_m"]}</max><resolution>0.05</resolution></range>\n'
        f'        <noise><type>gaussian</type><mean>0.0</mean><stddev>{std}</stddev></noise>\n      </lidar>\n'
        f'    </sensor>\n  </gazebo>\n</robot>\n'
    )


def generate_kicad_symbol(sku: str) -> str:
    key = sku.strip().upper()
    s = OFFLINE_SKUS.get(key, OFFLINE_SKUS["LRF200H"])
    is_422 = "422" in s["bus"]
    pins = [("1", "VCC"), ("2", "GND"), ("3", "RX+" if is_422 else "TXD_3V3"), ("4", "RX-" if is_422 else "RXD_3V3")]
    if is_422:
        pins += [("5", "TX+"), ("6", "TX-")]
    pin_lines = "\n".join(
        f'      (pin bidirectional line (at -7.62 {2.54 * (i + 1):.2f} 0) (length 2.54) '
        f'(name "{nm}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))'
        for i, (num, nm) in enumerate(pins)
    )
    return (
        f'(kicad_symbol_lib (version 20231120) (generator "erdi_lrf_sdk")\n'
        f'  (symbol "ERDI:{key}" (in_bom yes) (on_board yes)\n'
        f'    (property "Reference" "U" (at 0 2.54 0) (effects (font (size 1.27 1.27))))\n'
        f'    (property "Value" "ERDI_{key}" (at 0 0 0) (effects (font (size 1.27 1.27))))\n'
        f'    (property "Datasheet" "https://www.erdilrf.com/models/{key.lower()}/" (at 0 -2.54 0) (effects (font (size 1.27 1.27)) hide))\n'
        f'    (symbol "{key}_1_1"\n{pin_lines}\n    )\n  )\n)\n'
    )


def generate_digital_twin_bundle(sku: str) -> Dict[str, Any]:
    key = sku.strip().upper()
    s = OFFLINE_SKUS.get(key, OFFLINE_SKUS["LRF200H"])
    return {
        "sku": key,
        "wavelength_nm": s["wl"],
        "interface": s["bus"],
        "default_baud": s["baud"],
        "studio_url": f"{STUDIO_URL}?sku={key}",
        "fast_pi_eval_1pc": f"https://www.erdilrf.com/checkout/?sku={key}&qty=1",
        "ardupilot_param": (
            f"SERIAL2_PROTOCOL = 9\nSERIAL2_BAUD = {round(s['baud'] / 1000)}\n"
            f"RNGFND1_TYPE = 36\nRNGFND1_MIN_CM = {max(5, round(s['min_m'] * 100))}\n"
            f"RNGFND1_MAX_CM = {round(s['max_m'] * 90)}"
        ),
        "ros2_gazebo_urdf_xacro": generate_urdf_xacro(key),
        "kicad_v8_symbol": generate_kicad_symbol(key),
    }


TOOLS_SPEC = [
    {
        "name": "search_laser_rangefinder_catalog",
        "description": "Search ERDI 905nm & 1535nm Class 1 laser rangefinder OEM modules with live USD tier pricing (free worldwide DHL Express included) and competitor cross-references.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "SKU, competitor model (e.g. SF30, DLEM, LIDAR-Lite, TF03), bus, or application"},
                "quantity": {"type": "integer", "default": 1},
                "wavelength_nm": {"type": "integer", "description": "905 or 1535"},
                "min_range_m": {"type": "number"},
                "max_weight_g": {"type": "number"},
            },
        },
    },
    {
        "name": "match_erdi_oem_replacement_and_live_price",
        "description": "Match discontinued or long-lead competitor sensors (LightWare, Garmin LIDAR-Lite, Jenoptik DLEM, Vectronix, Benewake, Dimetix, SICK) to active-production ERDI modules with instant Fast PI links.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "competitor_or_keyword": {"type": "string"},
                "quantity": {"type": "integer", "default": 1},
                "wavelength_nm": {"type": "integer"},
            },
        },
    },
    {
        "name": "simulate_beer_lambert_field_range",
        "description": "Simulate real-world two-way Beer-Lambert atmospheric extinction and 10% diffuse-albedo range on dark/small targets (drones, buoys, vehicles) in fog or haze.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "required_range_m": {"type": "number", "default": 800},
                "wavelength_nm": {"type": "integer"},
                "visibility_km": {"type": "number", "default": 10.0},
                "target_albedo": {"type": "number", "default": 0.10},
                "target_size_m": {"type": "number", "default": 0.35},
            },
        },
    },
    {
        "name": "generate_robotics_digital_twin_and_driver",
        "description": "Generate ready-to-build ROS 2 + Gazebo Harmonic gpu_lidar URDF/Xacro, ArduPilot/Pixhawk .param, and KiCad v8 .kicad_sym schematic symbol for an ERDI laser rangefinder module.",
        "inputSchema": {
            "type": "object",
            "properties": {"sku": {"type": "string", "default": "LRF200H"}},
        },
    },
]


def handle_rpc(msg: Dict[str, Any], offline: bool = False) -> Optional[Dict[str, Any]]:
    method = str(msg.get("method") or "")
    mid = msg.get("id")
    params = msg.get("params") or {}
    if method.startswith("notifications/"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "initialize":
        pv = params.get("protocolVersion")
        if pv not in ("2024-11-05", "2025-03-26", "2025-06-18"):
            pv = "2025-03-26"
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": pv,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "io.github.ErdiTech/laser-rangefinder-mcp", "version": __version__},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS_SPEC}}
    if method == "tools/call":
        name = params.get("name")
        a = params.get("arguments") or {}
        if name == "search_laser_rangefinder_catalog":
            res = match_catalog(
                str(a.get("query") or ""),
                int(a.get("quantity") or 1),
                int(a.get("wavelength_nm") or 0),
                float(a.get("min_range_m") or 0),
                float(a.get("max_weight_g") or 0),
                offline=offline,
            )
        elif name == "match_erdi_oem_replacement_and_live_price":
            res = match_catalog(
                str(a.get("competitor_or_keyword") or ""),
                int(a.get("quantity") or 1),
                int(a.get("wavelength_nm") or 0),
                offline=offline,
            )
        elif name == "simulate_beer_lambert_field_range":
            res = simulate_link_budget(
                float(a.get("required_range_m") or 800),
                int(a.get("wavelength_nm") or 0),
                float(a.get("visibility_km") or 10.0),
                float(a.get("target_albedo") or 0.10),
                float(a.get("target_size_m") or 0.35),
            )
        elif name == "generate_robotics_digital_twin_and_driver":
            res = generate_digital_twin_bundle(str(a.get("sku") or "LRF200H"))
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]},
        }
    if mid is not None:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return None


def main() -> int:
    for line in sys.stdin:
        s = line.strip()
        if not s:
            continue
        try:
            msg = json.loads(s)
        except Exception:
            continue
        resp = handle_rpc(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
