# Release checks
- Fresh install, manual haul, first sale, hire, idle sale, equipment purchase, relaunch.
- Interrupt write, corrupt latest generation, invalid clock and long absence.
- Check small and tall screens, cutouts, drag versus tap, font scaling, muted sound and haptics.
- Check every unlock and final seal. Verify no content beyond 100 m.
- Profile frame time, draw calls, memory and battery on Android and iOS. Check signed builds outside Git.
Run tests/art.gd headless for kit validation. Use --resolution 780x540 --script tests/art.gd -- --frames on a graphical desktop to inspect contact and cargo frames.


Run tests/layout.gd with --resolution 1280x800 and --resolution 400x820. Append -- --shots to capture all seven menu states graphically. Test window resize, F11, number keys, scrolling over the world versus menus and save recovery across restarts. Unzip the Windows artifact before launching.

Run tests/detail.gd for first shift, outfit prices, ownership, v3 migration and corruption rejection. With an audio device, add -- --voice --shots and confirm narration starts, ends and sounds clear. Check silent fallback, Skip, Settings replay and Z. Verify phone thermal performance before release.

Run Godot with --resolution 1080x2400 --script tests/portrait.gd for a desktop mobile-effects comparison. It measures 120 frames per area after warmup. Test a real device separately for frame pacing during travel, hot and cold startup, memory pressure, touch, and sustained temperature. Check the 100 m discovery once, then re-enter after saving and confirm Work continues with the door shut.

Run tests/stack.gd with -- --shots in a graphical build. Check that clicking depth labels moves the crew, the gold marker follows, the lift reaches the surface and Z returns to the full stack. Confirm locked rooms stay hidden.


## Floor operations

Check one station per hire, Watch for each role, and 13 operators plus a resident on another floor. Claim each delivery once. Check survey clues and offline save equivalence. Run tests/operations.gd. Test iPhone rotation lock, safe areas, resume and full-crew performance on device before release.
