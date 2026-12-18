"""The shipped examples run end to end against a scripted fake serial port.

Frame under test: ``5C 02 11 EC`` is the data frame printed in the LRF100H manual
(4354 cm = 43.54 m).
"""

import os
import sys

import pytest

from erdi_lrf import protocol_b as pb
from erdi_lrf.models import get_model

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))

import jetson_orin_nano  # noqa: E402
import raspberry_pi  # noqa: E402
import read_distance  # noqa: E402
from test_device import factory  # noqa: E402

FRAME = bytes.fromhex("5C0211EC")


def test_manual_frame_is_valid():
    assert pb.parse_data_frame(FRAME, get_model("LRF100H")).metres == pytest.approx(43.54)


@pytest.mark.parametrize("mod", [read_distance, jetson_orin_nano, raspberry_pi])
def test_example_prints_manual_value(mod, capsys):
    f = factory(stream=FRAME * 3)
    argv = ["--model", "LRF100H", "--count", "2"]
    if mod is read_distance:
        argv += ["--port", "COM_TEST"]
    assert mod.main(argv, serial_factory=f) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[:2] == ["43.540 m", "43.540 m"]
