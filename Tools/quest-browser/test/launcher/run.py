"""Build the launcher instrumentation APK. Supply --device to run it against an installed Bellwake APK."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-tools", type=Path, required=True, help="Android SDK Build Tools directory")
    parser.add_argument("--android-jar", type=Path, required=True, help="Android SDK platform android.jar")
    parser.add_argument("--keystore", type=Path, required=True, help="Same signer as the installed game")
    parser.add_argument("--password-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Destination for the signed test APK")
    parser.add_argument("--device", help="Optional adb device serial")
    args = parser.parse_args()
    jar = args.android_jar.resolve()
    tools = args.build_tools.resolve()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    def sdk(name):
        if os.name == "nt":
            name += ".bat" if name in ("d8", "apksigner") else ".exe"
        return tools / name

    def run(*command):
        subprocess.run(command, check=True)

    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp)
        classes, dex = stage / "classes", stage / "dex"
        classes.mkdir()
        dex.mkdir()
        boot = os.pathsep.join(map(str, (jar, tools / "core-lambda-stubs.jar")))
        run("javac", "-source", "8", "-target", "8", "-bootclasspath", boot,
            "-d", classes, HERE / "LauncherRegression.java")
        run(sdk("d8"), "--min-api", "26", "--lib", jar, "--output", dex, *sorted(classes.rglob("*.class")))
        base, aligned, signed = (stage / name for name in ("base.apk", "aligned.apk", "signed.apk"))
        run(sdk("aapt2"), "link", "-I", jar, "--manifest", HERE / "AndroidManifest.xml", "-o", base)
        with zipfile.ZipFile(base, "a") as apk:
            apk.write(dex / "classes.dex", "classes.dex", compress_type=zipfile.ZIP_DEFLATED)
        run(sdk("zipalign"), "-f", "4", base, aligned)
        run(sdk("apksigner"), "sign", "--v4-signing-enabled", "false", "--ks", args.keystore.resolve(),
            "--ks-pass", "file:" + str(args.password_file.resolve()), "--out", signed, aligned)
        run(sdk("apksigner"), "verify", signed)
        signed.replace(output)
    print(f"Built {output}", flush=True)

    if args.device:
        adb = ["adb", "-s", args.device]
        run(*adb, "install", "-r", output)
        report = subprocess.check_output([*adb, "shell", "am", "instrument", "-w", "-r",
                                         "dev.wizzard.launcherregression/.LauncherRegression"], text=True, timeout=540)
        print(report)
        if "summary=PASS:" not in report or "INSTRUMENTATION_CODE: -1" not in report:
            raise SystemExit("Launcher regression failed")


if __name__ == "__main__":
    main()
