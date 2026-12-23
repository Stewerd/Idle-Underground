# Idle Underground
Portrait 3D idle mine for Android and iOS. Open project.godot in Godot 4.8 stable, then press F5. Gameplay work lives on development/gameplay.

Run Godot with --headless --path . --import before running --headless --path . --script tests/run.gd. Tests must use isolated storage.
See docs/HANDOFF.md and docs/PROGRESS.md before integration.

## Playing
Tap Mine stone, wait for the mill, sell and hire. Use Shop for transport and refining upgrades. Open Shafts to see the next quota and permit price. Swipe up or down on the scene to step through unlocked levels. The crew follows you. Surface changes the camera only.

## Local studio
Use PowerShell 7 to run pwsh -File tools/studio/studio.ps1 from the repository and visit http://127.0.0.1:8766/. Stop with Ctrl+C in the server terminal. Local status.json starts from report.json. Update its agents, done indices, task, events, stage and deadline (Unix milliseconds) for each assignment. Set finished false during a countdown. The page polls edit times and that report every three seconds. It cannot monitor external Claude sessions. Capture fresh test images with Godot --script tests/ui.gd -- --capture and then --script tests/ui.gd -- --tour --gallery. Refresh the page after replacing images. No private credentials required.

Run the nine suites listed in .github/workflows/check.yml. Tests use separate save slots. Use Godot 4.8 stable with a graphical display for captures.


## Windows playtest
Download IdleUnderground-Windows-x64 from the latest successful gameplay push in Actions. Extract the whole folder. Keep IdleUnderground.exe beside IdleUnderground.pck and launch the executable. This unsigned playtest is for Windows x64. For local development use F5 in Godot 4.8. Windows starts in a resizable landscape window. Phones keep portrait orientation.

Space or left click mines. S sells refined ore. D opens shafts. Scroll over the world or use Up and Down to switch depth. Home frames HQ. Number keys 1–5 follow the visible dock from left to right. Escape returns to the mine. F11 toggles fullscreen.

Z switches between the overview and close-up. Choose Settings → First shift for guidance based on current progress. Enable Sound and Tutorial voice to try device speech where available. Use Shop → Miner outfits for cosmetic finishes bought with earned coins.

Unlocking a shaft adds it below the previous one. All mines frames the full stack. Click a floor to select it, click the active floor to mine, or press Z for a close-up. The gold depth marks the active crew.


## Floor operations

After hiring, choose Floor upgrades (U) for local equipment and Fieldwork (T) for deliveries and surveys. Use Workers → Watch to follow any operator on this floor. For iPhone builds see docs/IOS.md.
