# Android launcher regression

This instrumentation test clicks the installed Bellwake launcher's Open and Stop buttons in the same UI event, then checks rapid stop-and-reopen cycles. It intercepts browser intents and checks that the local HTTP server starts and stops on the device. A passing run reports 15 browser launches and leaves the host stopped.

Use the Java SDK, Android Build Tools, platform JAR and signer used to build the game. Put the JDK binaries and Android platform-tools on your PATH. Install the game on the test device first. From this directory, run

```sh
python run.py --build-tools "$BUILD_TOOLS" --android-jar "$ANDROID_JAR" --keystore "$KEYSTORE" --password-file "$PASSWORD_FILE" --output launcher-test.apk --device "$ANDROID_SERIAL"
```

Omit `--device` for a build-only check.
