# Mature Product Hardware Integration & Provenance FAQ (16 Topics / 53 Claims)

Maintained by **ERDI TECH LTD (铒迪科技（成都）有限公司, Chengdu)**. Canonical interactive editions:
- English Handbook: <https://erditech.com/engineering-faq/>
- 中文溯源手册: <https://erditech.com/zh/engineering-faq/>
- Pre-Order Store Harness & Customs FAQ: <https://erdilrf.com/hardware-integration-faq/>
- Multilingual Engineering Q&A Forum: <https://community.erditech.com/>

Provenance tiers: **T1** = Controlled datasheet/manual; **T2** = Factory hardware confirmation for that exact SKU only; **T3** = Standard platform/bench verification procedure; **U** = Unverified in controlled files (never extrapolate across sibling SKUs).

## Q01. Which catalog should I use?
*三个目录各收录哪些产品？*

- **[T1 · `CATALOG` · `erdilrf.com`]** erdilrf.com: 59 laser models have published USD prices and online ordering: 47 rangefinder modules and 12 erbium-glass sources. *(Scope: Catalog scope only, not stock; Rev: 2026-12-30)*
- **[T1 · `CATALOG` · `specs.erdilrf.com`]** specs.erdilrf.com: 62 documented models include test conditions for 49 rangefinders and 13 laser sources. The store and documentation overlap. *(Scope: Catalog scope only, not stock; Rev: 2026-12-30)*
- **[T1 · `CATALOG` · `erdisensors.com`]** erdisensors.com: 16 thermal products are listed separately: uncooled LWIR cores, radiometric modules and civil UAV gimbals. *(Scope: Catalog scope only, not stock; Rev: 2026-12-30)*

## Q02. LR1000E2: what voltage does UART use?
*LR1000E2 的串口用什么电平？*

- **[T2 · `LR1000E2` · `uart_logic`]** The LR1000E2 uses 3.3 V UART logic. Higher input tolerance is not established. *(Scope: TXD/RXD only; Rev: 2026-09-14)*
- **[T2 · `LR1000E2` · `enable`]** On the confirmed LR1000E2 harness, SW-SHOT is high on the 5 V supply. Check the delivered harness before wiring. *(Scope: Confirmed harness only; Rev: 2026-10-14)*
- **[T2 · `LR1000E2` · `connector`]** The LR1000E2 test harness uses a six-position connector at 0.8 mm pitch. *(Scope: Test cable; Rev: 2026-09-14)*
- **[U · `LR1000E2` · `connector_code`]** The mating connector ordering code remains unverified. *(Scope: Mating connector; Rev: KB 2026-12-30)*

## Q03. LR1200E2: what did the factory confirm?
*LR1200E2 的串口和使能怎样配合？*

- **[T2 · `LR1200E2` · `uart_logic`]** The factory reported that LR1200E2 works with 3.3 V and 5 V logic. Exact input thresholds were not supplied. *(Scope: Verbal, LR1200E2 only; Rev: 2026-11-08)*
- **[T2 · `LR1200E2` · `enable`]** For UART control on the confirmed LR1200E2, the factory specified a high enable level. *(Scope: UART only; Rev: 2026-11-11)*
- **[T1 · `LR1200E2` · `inrush`]** About 350 mA is the LR1200E2 startup inrush figure. *(Scope: Startup only; Rev: KB 2026-12-30)*

## Q04. LR2000E2: is a 3.45 V rail in range?
*LR2000E2 用 3.45 V 供电合适吗？*

- **[T1 · `LR2000E2` · `supply`]** The LR2000E2 takes 3.3 to 5 V at the module. A nominal 3.45 V is within that range. *(Scope: Supply only; Rev: EN v1.2)*
- **[T1 · `LR2000E2` · `inrush`]** The LR2000E2 startup inrush is below 400 mA. *(Scope: Startup only; Rev: EN v1.2)*
- **[U · `LR2000E2` · `pulse_current`]** The peak current and pulse duration during a reading are unverified. *(Scope: Measurement transient; Rev: KB 2026-12-30)*
- **[U · `LR2000E2` · `idle_current`]** Idle current still needs measurement. *(Scope: Idle mode; Rev: KB 2026-12-30)*
- **[T3 · `LR2000E2` · `capacitance`]** Check the voltage at the module during startup and ranging before choosing local capacitance. *(Scope: Design check only; Rev: KB 2026-12-30)*

## Q05. LR2000E2: can SW-SHOT be tied high?
*LR2000E2 的 SW-SHOT 能一直拉高吗？*

- **[U · `LR2000E2` · `enable`]** The LR2000E2 pin table and test instructions disagree on SW-SHOT polarity. Confirm the delivered option before fixing the level. *(Scope: Pin 6, polarity and continuous enable; Rev: EN v1.2)*
- **[U · `LR2000E2` · `uart_logic`]** The supply range does not specify LR2000E2 TXD or RXD voltage limits. *(Scope: UART only; Rev: KB 2026-12-30)*
- **[U · `LR2000E2` · `connector`]** The LR2000E2 drawing shows six pins but does not identify a mating connector series. *(Scope: Connector selection; Rev: KB 2026-12-30)*

## Q06. SPD1200S2G: does the enable rating apply to UART?
*SPD1200S2G 的使能电压能当作串口电压吗？*

- **[T1 · `SPD1200S2G` · `enable`]** The SPD1200S2G Chinese manual ties SW-SHOT high to VCC in the test setup. Check the supplied option. *(Scope: Test setup only; Rev: CN v1.2 2025-10)*
- **[U · `SPD1200S2G` · `uart_logic`]** The SPD1200S2G manual specifies UART-TTL but no verified TX or RX voltage limits. Do not infer them from SW-SHOT. *(Scope: §7.2 caution only. Disputed English PDF excluded.; Rev: CN v1.2)*

## Q07. SPD1200N2: what does TTL tell me?
*SPD1200N2 的 TTL 说明了什么？*

- **[T2 · `SPD1200N2` · `uart_type`]** The factory confirmed TTL on the SPD1200N2. The signal level does not track the supply voltage. *(Scope: Reply #22, interface type only; Rev: 2026-12-15)*
- **[U · `SPD1200N2` · `uart_logic`]** The SPD1200N2 TX and RX voltages remain unconfirmed. We still need the input thresholds and tolerance. *(Scope: Delivered revision; Rev: KB 2026-12-30)*
- **[U · `SPD1200N2` · `enable`]** The SPD1200N2 documents disagree on SW-SHOT. Check pin orientation for this batch before wiring. Confirm polarity and timing separately. *(Scope: Delivered harness and revision; Rev: KB 2026-12-30)*

## Q08. LRF22VB: does Stop Ranging put it to sleep?
*LRF22VB 停测后就休眠了吗？*

- **[T1 · `LRF22VB` · `stop`]** The LRF22VB UART stop command stops measurement. It does not document a sleep mode. *(Scope: UART stop and start; Rev: V3.0 p.5)*
- **[U · `LRF22VB` · `stop_current`]** Stopped current is unverified. The average and peak operating figures do not describe this state. *(Scope: Powered after Stop Ranging; Rev: KB 2026-12-30)*
- **[U · `LRF22VB` · `cold_start`]** Time from power on to the first valid reading is unverified. *(Scope: Cold start; Rev: KB 2026-12-30)*
- **[U · `LRF22VB` · `resume`]** Time from a restart command to the first valid reading needs a separate measurement. *(Scope: Resume while powered; Rev: KB 2026-12-30)*
- **[T3 · `LRF22VB` · `power_gate`]** Test external power switching separately. Check for current entering through signal lines with the supply off. *(Scope: Host design guidance only; Rev: KB 2026-12-30)*

## Q09. LRF22VB: will a new I²C address persist?
*LRF22VB 修改 I²C 地址后断电会丢吗？*

- **[T1 · `LRF22VB` · `address`]** The default seven-bit address is 0x52. The address register is 0x0C. *(Scope: I²C register map; Rev: V3.0)*
- **[T2 · `LRF22VB` · `address_retention`]** The factory confirmed that a modified LRF22VB address survives power loss. *(Scope: Reply #21, not a local bench test; Rev: 2026-12-15)*
- **[U · `LRF22VB` · `multi_board`]** Initial setup of several boards sharing one address remains unverified. *(Scope: Shared bus; Rev: KB 2026-12-30)*

## Q10. SPD1200N0: how can I mount it?
*SPD1200N0 没有安装孔怎么固定？*

- **[T1 · `SPD1200N0` · `mount`]** The SPD1200N0 drawing shows a cylindrical housing 15.7 mm in diameter and 21.3 mm long, with no mounting holes marked. *(Scope: Housing drawing; Rev: KB 2026-12-30)*
- **[T3 · `SPD1200N0` · `mount_option`]** A split clamp or collet is a fixture concept to evaluate. Check optical clearance and movement on a prototype. *(Scope: Concept only, not validated; Rev: KB 2026-12-30)*
- **[U · `SPD1200N0` · `mount_load`]** No approved clamp load or torque has been verified. *(Scope: Mounting approval pending; Rev: KB 2026-12-30)*

## Q11. SPD1200N4: can I machine the plate now?
*SPD1200N4 能直接按说明开安装孔吗？*

- **[T1 · `SPD1200N4` · `mount`]** The SPD1200N4 drawing calls out four M1.6 positions on the front plate. *(Scope: Front plate; Rev: KB 2026-12-30)*
- **[U · `SPD1200N4` · `mount_pitch`]** Hole spacing is not dimensioned. Check the drawing revision before machining. *(Scope: Do not scale screenshots; Rev: KB 2026-12-30)*

## Q12. Is a Class 1 entry an independent IEC 60825-1 report?
*规格书上的 Class 1 能替代独立的 IEC 60825-1 报告吗？*

- **[T1 · `ER300` · `classification`]** The ER300 Class 1 entry is a manufacturer declaration. *(Scope: Datasheet entry only; Rev: KB 2026-12-30)*
- **[U · `ER300` · `iec_report`]** No independent IEC 60825-1 report for the ER300 has been verified in our files. *(Scope: ISO 9001 and EMC documents cannot substitute; Rev: KB 2026-12-30)*
- **[U · `ER300` · `pump_leakage`]** We have no verified pump leakage result for the ER300. *(Scope: Separate measurement required; Rev: KB 2026-12-30)*
- **[T1 · `ER500` · `classification`]** The ER500 Class 1 entry is a manufacturer declaration. *(Scope: Datasheet entry only; Rev: KB 2026-12-30)*
- **[U · `ER500` · `iec_report`]** No independent IEC 60825-1 report for the ER500 has been verified in our files. *(Scope: ISO 9001 and EMC documents cannot substitute; Rev: KB 2026-12-30)*
- **[U · `ER500` · `pump_leakage`]** We have no verified pump leakage result for the ER500. *(Scope: Separate measurement required; Rev: KB 2026-12-30)*
- **[T1 · `ER800` · `classification`]** The ER800 Class 1 entry is a manufacturer declaration. *(Scope: Datasheet entry only; Rev: KB 2026-12-30)*
- **[U · `ER800` · `iec_report`]** No independent IEC 60825-1 report for the ER800 has been verified in our files. *(Scope: ISO 9001 and EMC documents cannot substitute; Rev: KB 2026-12-30)*
- **[U · `ER800` · `pump_leakage`]** We have no verified pump leakage result for the ER800. *(Scope: Separate measurement required; Rev: KB 2026-12-30)*

## Q13. LRF600H: does supply voltage change the serial level?
*LRF600H 的串口电平会随供电变化吗？*

- **[T2 · `LRF600H` · `uart_logic`]** The factory confirmed fixed 3.3 V TX and RX logic on the LRF600H, independent of its 9 to 36 V supply. *(Scope: LRF600H only; Rev: 2026-11-16)*

## Q14. Why is my distance off by a factor of ten?
*为什么距离读数差了十倍？*

- **[T1 · `LRF22VB` · `distance_unit`]** The LRF22VB example reports distance in millimetres. *(Scope: Default protocol; Rev: KB 2026-12-30)*
- **[T1 · `LRF50H` · `distance_unit`]** The LRF50H example reports distance in centimetres. *(Scope: Default protocol; Rev: KB 2026-12-30)*
- **[U · `LRF50H` · `uart_logic`]** The LRF50H supply rating does not confirm the UART voltage. *(Scope: TXD and RXD; Rev: KB 2026-12-30)*

## Q15. How do I check ArduPilot or PX4 compatibility?
*怎么核对 ArduPilot 或 PX4 能否配合使用？*

- **[T3 · `GENERAL` · `driver_validation`]** Match the driver to the model and firmware. Check the frame format and checksum, then replay a known distance to verify units. *(Scope: Review procedure only; Rev: KB 2026-12-30)*
- **[U · `GENERAL` · `driver_support`]** UART and available code alone do not establish flight controller support. *(Scope: Verify each firmware pair; Rev: KB 2026-12-30)*

## Q16. Can a Y16 stream be read directly as temperature?
*Y16 数据可以直接当温度读吗？*

- **[T3 · `GENERAL` · `radiometry`]** Match the output mode to the calibration sheet for this core. Verify scale and offset against a reference. Check invalid pixels during correction events. *(Scope: Integration checklist only; Rev: KB 2026-12-30)*
- **[U · `GENERAL` · `y16`]** Y16 alone leaves the units and conversion unknown. Absolute accuracy needs separate validation. *(Scope: Model and firmware required; Rev: KB 2026-12-30)*
