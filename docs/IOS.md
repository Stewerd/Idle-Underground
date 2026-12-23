# iPhone playtest

Register com.stewerd.idleunderground and create the iOS record in App Store Connect. Confirm the team in export_presets.cfg before signing. A push to development/gameplay with [ios] in the commit message requests an unsigned macOS build and an Xcode project artifact from Mine checks.

On a Mac with Xcode, extract both archives, open Underground.xcodeproj and select the app target. Choose your Apple Developer team with automatic signing. Verify the bundle ID and build number. Choose Any iOS Device, Product → Archive, then Distribute App → App Store Connect → Upload. Keep credentials and signing material outside the repository.

After processing, complete any compliance questions in App Store Connect, add the build and your account to an internal TestFlight group, and install through TestFlight. No public submission is needed.
