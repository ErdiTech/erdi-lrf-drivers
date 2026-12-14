"""Transport tests against a scripted fake serial port -- no hardware needed."""

import pytest

from erdi_lrf import protocol_a as pa
from erdi_lrf import protocol_b as pb
from erdi_lrf.device import ErdiLRF
from erdi_lrf.errors import ProtocolHoldError, UndocumentedError
from erdi_lrf.models import get_model


class FakeSerial:
    """A serial port that answers requests from a scripted response map."""

    def __init__(self, responses=None, stream=b""):
        self.responses = responses or {}
        self.rx = bytearray(stream)
        self.written = bytearray()
        self.closed = False

    def write(self, data):
        self.written += data
        reply = self.responses.get(bytes(data))
        if reply:
            self.rx += reply
        return len(data)

    def read(self, n=1):
        chunk = bytes(self.rx[:n])
        del self.rx[:n]
        return chunk

    def reset_input_buffer(self):
        self.rx.clear()

    def close(self):
        self.closed = True


def factory(responses=None, stream=b""):
    fake = FakeSerial(responses, stream)

    def make(port, baud, timeout):
        fake.port, fake.baud, fake.timeout = port, baud, timeout
        return fake

    make.fake = fake
    return make


def a_reply(function, sta, raw):
    body = bytes([0x55, 0xAA, function, sta, 0xFF, raw >> 8, raw & 0xFF])
    return body + bytes([pa.rx_checksum(body)])


def test_family_a_single_measurement_round_trip():
    f = factory({pa.single_shot(): a_reply(pa.FN_SINGLE, 1, 42)})
    with ErdiLRF("COM_TEST", model="LR1000E2", serial_factory=f) as lrf:
        m = lrf.measure()
    assert m.raw == 42
    assert m.metres == pytest.approx(4.2)
    assert f.fake.written.startswith(pa.single_shot())
    assert f.fake.baud == 115200


def test_family_a_measurement_survives_leading_garbage():
    reply = a_reply(pa.FN_SINGLE, 1, 1500)
    f = factory({pa.single_shot(): b"\x00\x55\x99" + reply})
    with ErdiLRF("COM_TEST", model="LR2000E2", serial_factory=f) as lrf:
        assert lrf.measure().metres == pytest.approx(150.0)


def test_family_b_measurement_reads_a_stream_frame():
    spec = get_model("LRF100H")
    f = factory(stream=pb.build_data_frame(4354, spec) * 3)
    with ErdiLRF("COM_TEST", model="LRF100H", serial_factory=f) as lrf:
        assert lrf.measure().metres == pytest.approx(43.54)
    assert f.fake.baud == 460800


def test_family_b_stream_yields_successive_frames():
    spec = get_model("LRF22VB")
    raws = [1000, 2000, 3000]
    payload = b"".join(pb.build_data_frame(r, spec) for r in raws)
    f = factory(stream=payload)
    with ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f) as lrf:
        got = []
        it = lrf.stream()
        for m in it:
            got.append(m.raw)
            if len(got) == len(raws):
                break
        it.close()
    assert got == raws


def test_read_serial_number_over_the_wire():
    f = factory({pb.read_serial_number_4(): bytes.fromhex("5A8D0410010000 5D".replace(" ", ""))})
    with ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f) as lrf:
        assert lrf.read_serial_number() == 272


def test_read_serial_number_lrf50vb_sends_its_own_printed_frame():
    """LRF50VB manual p.5: request 5A 0D 02 0D 0D 0D 0D BC, reply 5A 8D 02 10 01 00 00 5F."""
    request = bytes.fromhex("5A0D020D0D0D0DBC")
    f = factory({request: bytes.fromhex("5A8D02100100005F")})
    with ErdiLRF("COM_TEST", model="LRF50VB", serial_factory=f) as lrf:
        assert lrf.read_serial_number() == 272
        assert bytes(lrf.ser.written) == request


@pytest.mark.parametrize("model, first, second", [
    ("LRF50VB", "5A0D020D0D0D0DBC", "5A0D040D0D0D0DBA"),
    ("LRF22VB", "5A0D040D0D0D0DBA", "5A0D020D0D0D0DBC"),
])
def test_read_serial_number_vb_tries_the_other_printed_form_when_silent(model, first, second):
    """The two VB manuals print different length bytes; a silent module gets the other form once."""
    first, second = bytes.fromhex(first), bytes.fromhex(second)
    f = factory({second: bytes.fromhex("5A8D04100100005D")})
    with ErdiLRF("COM_TEST", model=model, timeout=0.05, serial_factory=f) as lrf:
        assert lrf.read_serial_number() == 272
        assert bytes(lrf.ser.written) == first + second


def test_read_serial_number_vb_tries_the_other_form_after_only_a_foreign_reply():
    """A reply to another command (5A 8B ... Set frequency) is not an answer to the first form."""
    first = bytes.fromhex("5A0D020D0D0D0DBC")
    second = bytes.fromhex("5A0D040D0D0D0DBA")
    f = factory({first: bytes.fromhex("5A8B02E70388"), second: bytes.fromhex("5A8D04100100005D")})
    with ErdiLRF("COM_TEST", model="LRF50VB", timeout=0.05, serial_factory=f) as lrf:
        assert lrf.read_serial_number() == 272
        assert bytes(lrf.ser.written) == first + second


def test_lrf50vb_two_byte_reply_waits_for_the_longer_form_until_the_timeout():
    """Documented trade-off: a module that only sends the length-byte form answers after one timeout."""
    import time
    request = bytes.fromhex("5A0D020D0D0D0DBC")
    f = factory({request: bytes.fromhex("5A8D0210015F")})
    with ErdiLRF("COM_TEST", model="LRF50VB", timeout=0.1, serial_factory=f) as lrf:
        t0 = time.monotonic()
        assert lrf.read_serial_number() == 272
        assert time.monotonic() - t0 >= 0.09


def test_read_serial_number_vb_raises_when_neither_form_is_answered():
    from erdi_lrf.errors import NoReplyError
    with ErdiLRF("COM_TEST", model="LRF50VB", timeout=0.05, serial_factory=factory({})) as lrf:
        with pytest.raises(NoReplyError):
            lrf.read_serial_number()
        assert bytes(lrf.ser.written) == bytes.fromhex("5A0D020D0D0D0DBC5A0D040D0D0D0DBA")


def test_lrf50vb_serial_is_read_in_full_when_a_shorter_prefix_also_verifies():
    """5A 8D 02 10 01 5F 00 00: the first six bytes verify too, but the serial is 0x005F0110."""
    request = bytes.fromhex("5A0D020D0D0D0DBC")
    f = factory({request: bytes.fromhex("5A8D0210015F0000")})
    with ErdiLRF("COM_TEST", model="LRF50VB", serial_factory=f) as lrf:
        assert lrf.read_serial_number() == 0x005F0110


def test_lrf50vb_serial_accepts_a_two_byte_reply_if_that_is_all_that_arrives():
    request = bytes.fromhex("5A0D020D0D0D0DBC")
    f = factory({request: bytes.fromhex("5A8D0210015F")})
    with ErdiLRF("COM_TEST", model="LRF50VB", timeout=0.05, serial_factory=f) as lrf:
        assert lrf.read_serial_number() == 272


def test_command_ignores_a_stale_reply_left_in_the_input_buffer():
    stale = bytes.fromhex("5A8D04100100005D")
    f = factory({pb.read_software_version(): bytes.fromhex("5A9602030262")}, stream=stale)
    with ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f) as lrf:
        assert lrf.read_software_version() == "2.3"


def test_command_reply_is_cut_by_its_length_byte_not_by_a_lucky_prefix():
    """Reply 5A 9B 02 62 00 00: the four-byte prefix 5A 9B 02 62 verifies by coincidence."""
    request = pb.read_frequency()
    f = factory({request: bytes.fromhex("5A9B02620000")})
    with ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f) as lrf:
        reply = lrf._command_b(request, pb.CMD_READ_FREQUENCY)
        assert reply.data == bytes.fromhex("6200")


def test_command_skips_a_reply_to_another_command_and_returns_its_own():
    request = pb.read_software_version()
    f = factory({request: bytes.fromhex("5A8B02E70388") + bytes.fromhex("5A9602030262")})
    with ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f) as lrf:
        assert lrf.read_software_version() == "2.3"


def test_data_frame_bytes_that_look_like_a_reply_do_not_abort_the_command():
    """5C 5A A5 00 is a valid data frame; followed by 5A its tail reads as a 4-byte 5A frame."""
    request = pb.read_software_version()
    f = factory({request: bytes.fromhex("5C5AA500") + bytes.fromhex("5A9602030262")})
    with ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f) as lrf:
        assert lrf.read_software_version() == "2.3"


def test_command_reports_the_other_reply_when_its_own_never_arrives():
    from erdi_lrf.errors import FrameError
    request = pb.read_software_version()
    f = factory({request: bytes.fromhex("5A8B02E70388")})
    with ErdiLRF("COM_TEST", model="LRF22VB", timeout=0.05, serial_factory=f) as lrf:
        with pytest.raises(FrameError) as exc:
            lrf.read_software_version()
        assert "0x0B" in str(exc.value)


def test_read_serial_number_lrf50h_sends_its_own_printed_frame():
    """LRF50H manual: request 5A 0D 02 0D 0D D6, reply 5A 8D 02 10 01 5F."""
    request = bytes.fromhex("5A0D020D0DD6")
    f = factory({request: bytes.fromhex("5A8D0210015F")})
    with ErdiLRF("COM_TEST", model="LRF50H", serial_factory=f) as lrf:
        assert lrf.read_serial_number() == 272
        assert bytes(lrf.ser.written) == request


def test_read_software_version_over_the_wire():
    f = factory({pb.read_software_version(): bytes.fromhex("5A960203026 2".replace(" ", ""))})
    with ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f) as lrf:
        assert lrf.read_software_version() == "2.3"


def test_spd1200d03_refuses_to_guess_a_baud_rate():
    f = factory()
    with pytest.raises(UndocumentedError) as exc:
        ErdiLRF("COM_TEST", model="SPD1200D03", serial_factory=f)
    assert "BAUD CONFLICT" in str(exc.value)


def test_spd1200d03_works_when_the_baud_rate_is_given_explicitly():
    f = factory({pa.single_shot(): a_reply(pa.FN_SINGLE, 1, 42)})
    with ErdiLRF("COM_TEST", model="SPD1200D03", baud=115200, serial_factory=f) as lrf:
        m = lrf.measure(raise_on_failure=False)
    assert m.raw == 42
    assert m.metres is None


def test_continuous_is_refused_on_models_with_a_protocol_hold():
    f = factory()
    with ErdiLRF("COM_TEST", model="LRF3000A1", serial_factory=f) as lrf:
        with pytest.raises(ProtocolHoldError):
            next(lrf.stream())


def test_continuous_proceeds_when_the_hold_is_acknowledged():
    reply = a_reply(pa.FN_SINGLE, 1, 5000)   # the manual's recorded reply uses 0x88
    f = factory({pa.continuous(): reply * 2})
    with ErdiLRF("COM_TEST", model="LRF3000A1", serial_factory=f) as lrf:
        it = lrf.stream(acknowledge_protocol_hold=True)
        assert next(it).metres == pytest.approx(500.0)
        it.close()


def test_undocumented_capabilities_raise_rather_than_improvise():
    f = factory()
    with ErdiLRF("COM_TEST", model="LRF1500H", serial_factory=f) as lrf:
        with pytest.raises(UndocumentedError):
            lrf.read_frequency()
    with ErdiLRF("COM_TEST", model="LR1000E2", serial_factory=f) as lrf:
        with pytest.raises(UndocumentedError):
            lrf.read_serial_number()
    with ErdiLRF("COM_TEST", model="LRF3000A1", serial_factory=f) as lrf:
        with pytest.raises(UndocumentedError):
            lrf.set_ld_always_on(True)


def test_set_baud_uses_the_models_own_type_table():
    f = factory()
    with ErdiLRF("COM_TEST", model="LR1000E2", serial_factory=f) as lrf:
        lrf.set_baud(56000)                       # TYPE 05 in the LR table
    assert f.fake.written[:3] == b"\x55\xaa\x05"

    f2 = factory()
    with ErdiLRF("COM_TEST", model="SPD1200D03", baud=9600, serial_factory=f2) as lrf:
        lrf.set_baud(57600)                       # TYPE 05 in the D03 table, in D4
    assert f2.fake.written[:3] == b"\x55\xaa\x01"
    assert f2.fake.written[6] == 0x05


def test_set_baud_refuses_a_rate_missing_from_the_models_table():
    f = factory()
    with ErdiLRF("COM_TEST", model="SPD1200D03", baud=9600, serial_factory=f) as lrf:
        with pytest.raises(UndocumentedError):
            lrf.set_baud(128000)                  # in the LR table, not in D03's


def test_close_stops_a_running_stream():
    spec = get_model("LRF22VB")
    f = factory(stream=pb.build_data_frame(1234, spec) * 4)
    lrf = ErdiLRF("COM_TEST", model="LRF22VB", serial_factory=f)
    it = lrf.stream()
    next(it)
    lrf.close()
    assert f.fake.closed


class ShortWriteSerial(FakeSerial):
    """A port that accepts only part of each write, like a loaded USB adapter."""

    def __init__(self, accept):
        super().__init__()
        self.accept = accept

    def write(self, data):
        self.written += data[:self.accept]
        return self.accept


def test_short_write_raises_instead_of_waiting_for_a_reply():
    """A partially accepted command must raise, not block for a reply that cannot come."""
    serial = ShortWriteSerial(accept=2)
    dev = ErdiLRF("/dev/fake", model="LRF3000A1", serial_factory=lambda *a, **k: serial)
    try:
        with pytest.raises(OSError):
            dev.measure()
    finally:
        dev.close()


def test_full_write_does_not_raise():
    serial = FakeSerial(responses={bytes(pa.single_shot()): b"\x55\xaa"})
    dev = ErdiLRF("/dev/fake", model="LRF3000A1", serial_factory=lambda *a, **k: serial)
    try:
        dev._write(b"\x55\xaa")          # exactly the requested length
    finally:
        dev.close()
