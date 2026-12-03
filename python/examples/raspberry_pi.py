"""Read an ERDI laser rangefinder on a Raspberry Pi hardware UART.

Wiring (GPIO header, 3.3 V logic; check the logic level of your model):
    module TX  -> pin 10 (GPIO15, RXD)
    module RX  -> pin 8  (GPIO14, TXD)
    module GND -> pin 6
    module VCC -> its own supply, per the model's manual

One-time setup: sudo raspi-config -> Interface Options -> Serial Port ->
login shell over serial: No, serial port hardware: Yes; then reboot.

    pip install erdi-lrf
    python raspberry_pi.py --model LRF100H

/dev/serial0 is the Pi's alias for the primary UART. A USB-TTL adapter on
/dev/ttyUSB0 also works (--port /dev/ttyUSB0).
Guide: https://erdilrf.com/knowledge/raspberry-pi-laser-rangefinder-uart/?utm_source=github&utm_medium=example&utm_campaign=erdi-lrf-python
"""

import argparse
import sys

from read_distance import read


def main(argv=None, serial_factory=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", required=True)
    ap.add_argument("--port", default="/dev/serial0")
    ap.add_argument("--count", type=int, default=20)
    args = ap.parse_args(argv)
    read(args.port, args.model, args.count, serial_factory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
