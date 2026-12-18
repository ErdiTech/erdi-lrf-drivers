# ErdiLRF (Arduino library)

Arduino / ESP32 driver for ERDI UART laser rangefinder modules.

Two protocol families are covered: the 8-byte `55 AA` command/response protocol
(LR1000E–LR2000E, LRF1200A1, LRF3000A1, SPD1200N, SPD1200S2G, LRF10VB) and the
free-running `5C` data-frame stream (LRF50H–LRF1500H, LRF22VB, LRF50VB).

## Install

Arduino IDE: **Sketch → Include Library → Manage Libraries**, search for `ErdiLRF`.

PlatformIO: add `erdi-tech/ErdiLRF` to `lib_deps`.

## Minimal sketch

```cpp
#include <ErdiLRF.h>

ErdiLRF lrf(Serial1, "LRF3000A1");

void setup() {
  Serial.begin(115200);
  Serial1.begin(115200);
}

void loop() {
  ErdiLRF::Reading r = lrf.measure();
  if (r.ok) Serial.println(r.metres);
  delay(100);
}
```

## Documentation

- Model table, wiring and the wire protocol:
  <https://github.com/ErdiTech/erdi-lrf-drivers#readme>
- Specifications with the verbatim test condition for each range figure:
  <https://specs.erdilrf.com/models/>
- Python library and ROS 2 node live in the same repository:
  <https://github.com/ErdiTech/erdi-lrf-drivers>

Licensed under the MIT licence; see `LICENSE`.
