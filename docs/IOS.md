# iPhone playtest

The Apple record for com.stewerd.idleunderground is 6850957039. Use the existing Owner Playtest group. Confirm the team in export_presets.cfg before signing. A push to development/gameplay with [ios] in the commit message requests an unsigned macOS build and an Xcode project artifact from Mine checks.

On a Mac with Xcode, extract both archives, open Underground.xcodeproj and select the app target. Choose your Apple Developer team with automatic signing. Verify the bundle ID and build number. Choose Any iOS Device, Product → Archive, then Distribute App → TestFlight Internal Only. Keep credentials and signing material outside the repository.

After processing, complete any compliance questions in App Store Connect, add the build and your account to an internal TestFlight group, and install through TestFlight. No public submission is needed.

Xcode 26.3 completed an unsigned iOS archive in Actions run 48. Run 50 failed at cloud signing with App Manager access. An unsigned archive cannot be installed through TestFlight. Keep privileged upload steps out of routine CI.
