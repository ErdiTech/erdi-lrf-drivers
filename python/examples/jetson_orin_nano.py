"""Read an ERDI laser rangefinder on a Jetson Orin Nano / Nano 40-pin header UART.

Wiring (3.3 V logic on the 40-pin header; check the logic level of your model):
    module TX  -> header pin 10 (UART1_RXD)
    module RX  -> header pin 8  (UART1_TXD)
    module GND -> header pin 6 (GND)
    module VCC -> its own supply, per the model's manual

The header UART is /dev/ttyTHS1 on the Orin Nano and Nano developer kits (it can
differ on other carrier boards). One-time setup:

    sudo usermod -aG dialout $USER      # then log out and in again
    pip install erdi-lrf
    python jetson_orin_nano.py --model LRF50H

No header UART, or it does not transmit on your JetPack release? A USB-TTL
adapter on /dev/ttyUSB0 works the same: pass --port /dev/ttyUSB0.
Full guide: https://erdilrf.com/knowledge/jetson-laser-rangefinder-uart/?utm_source=github&utm_medium=example&utm_campaign=erdi-lrf-python
"""

import argparse
import os
import sys

from read_distance import read

DEFAULT_PORT = "/dev/ttyTHS1"


def main(argv=None, serial_factory=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", required=True, help="exact model, e.g. LRF50H")
    ap.add_argument("--port", default=DEFAULT_PORT)
    ap.add_argument("--count", type=int, default=20)
    args = ap.parse_args(argv)
    if serial_factory is None:
        if not os.path.exists(args.port):
            print(f"{args.port} not found; list ports with: ls /dev/ttyTHS* /dev/ttyUSB*", file=sys.stderr)
            return 2
        if not os.access(args.port, os.R_OK | os.W_OK):
            print(f"no permission on {args.port}; run: sudo usermod -aG dialout $USER (then log in again)", file=sys.stderr)
            return 2
    read(args.port, args.model, args.count, serial_factory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
