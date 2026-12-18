"""Print distance readings from an ERDI laser rangefinder module.

    pip install erdi-lrf
    python read_distance.py --port /dev/ttyUSB0 --model LRF100H --count 10

Works on Linux, Windows and macOS. Baud rate, framing and the cm / mm scaling
come from the model table, so only the port and the exact model are needed.
Hardware and model pages: https://erdilrf.com/models/?utm_source=github&utm_medium=example&utm_campaign=erdi-lrf-python
"""

import argparse
import sys

from erdi_lrf import ErdiLRF


def read(port, model, count, serial_factory=None, out=print):
    """Read ``count`` measurements and print them; returns the list of metres."""
    kwargs = {"serial_factory": serial_factory} if serial_factory else {}
    values = []
    with ErdiLRF(port, model=model, **kwargs) as lrf:
        for m in lrf.stream():
            if getattr(m, "out_of_range", False):
                out("out of range")
            elif m.metres is None:
                out(f"raw={m.raw} (no documented distance scaling for this model)")
            else:
                out(f"{m.metres:.3f} m")
                values.append(m.metres)
            if len(values) >= count:
                break
    return values


def main(argv=None, serial_factory=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", required=True, help="serial port, e.g. /dev/ttyUSB0 or COM3")
    ap.add_argument("--model", required=True, help="exact model, e.g. LRF100H (erdi-lrf models)")
    ap.add_argument("--count", type=int, default=10, help="valid readings to print")
    args = ap.parse_args(argv)
    read(args.port, args.model, args.count, serial_factory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
