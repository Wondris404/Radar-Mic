"""Regression coverage for bounded, chunk-based serial decoding."""
import random
import unittest

from radar_mic.protocol import LineDecoder, MAX_LINE


class LineDecoderTests(unittest.TestCase):
    def test_fragmentation_and_resynchronization(self):
        wire = (b"a" * MAX_LINE + b"\r\n" + b"x" * (MAX_LINE + 1)
                + b"\n" + b"y" * 10000 + b"\nvalid\n\xff\n\n")
        expected = ["a" * MAX_LINE, "valid", "\ufffd", ""]
        for width in (1, 2, 17, 240, 241, 1024, len(wire)):
            decoder = LineDecoder()
            actual = []
            for start in range(0, len(wire), width):
                actual.extend(decoder.feed(wire[start:start + width]))
                self.assertLessEqual(len(decoder.buffer), MAX_LINE + 1)
            self.assertEqual(actual, expected)
            self.assertFalse(decoder.discard)

    def test_random_chunk_boundaries(self):
        rng = random.Random(47)
        raw = [bytes(rng.choice((65, 66, 13, 255)) for _ in range(rng.randrange(500)))
               for _ in range(200)]
        wire = b"\n".join(raw) + b"\n"
        expected = [line.removesuffix(b"\r").decode("ascii", errors="replace")
                    for line in raw if len(line.removesuffix(b"\r")) <= MAX_LINE]
        decoder = LineDecoder()
        actual = []
        start = 0
        while start < len(wire):
            width = rng.randrange(1, 1000)
            actual.extend(decoder.feed(wire[start:start + width]))
            self.assertLessEqual(len(decoder.buffer), MAX_LINE + 1)
            start += width
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
