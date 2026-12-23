# Runtime
Keep fixed-step simulation separate from rendering. Commands validate before changing state. Views consume signals. Only persistent model fields enter versioned saves. Use the same production steps for elapsed time and active play. Never deserialize objects from saves.
core/mine.gd runs downstream-first whole-second ticks. Selected shaft receives mining, previously mined queues drain against shared limits first. core/career.gd awards accepted production. core/wallet.gd stores an arbitrary-length balance as base-billion limbs with signed 64-bit individual transactions. core/save.gd verifies a staged checksum and renames into the older of two generations. v3 migrates v1/v2 into the 5 m bin. Recovery selects the newest valid generation. This is integrity checking for accidents only. Offline simulation caps at eight hours and ignores negative elapsed time.

The cutaway maps depth indices to fixed 4.65 m scene intervals. Depth labels use the configured real depths. Unlocked rooms and deposits stay visible together. The crew, cargo, lift, hit effects and close-up camera follow the selected zone. Selection uses the orthographic camera ray at the rails. Save data and production rules are unchanged.


## Floor operations

Version 5 migrates the v4 save on first launch into a separate slot. Floors owns persistent local upgrades, orders and surveys. Workshop maps each travelling hire and each floor hire to one animated station. Station roles illustrate crew work. The production simulation accounts for their combined ore output.
