"""Walk each specified volume through ordinary game controls in parallel.

Every browser starts at its volume's entrance and uses the normal game clock.
Pass the same output folder on retry to retain completed runs of the same build.
The independent fresh-save playthrough is Tools/bellwake/web/playtest.py.
"""

import argparse
import asyncio
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen


async def run(args):
    with urlopen(args.url, timeout=45) as response:
        build = hashlib.sha256(response.read()).hexdigest()
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    runner = Path(__file__).with_name("walk_volume.py")
    queue = asyncio.Queue()
    for index in sorted(set(args.indices)):
        queue.put_nowait(index)
    failures = []

    async def worker():
        while not queue.empty():
            index = queue.get_nowait()
            target = output / f"volume-{index:02}.json"
            if (
                target.exists()
                and json.loads(target.read_text()).get("bundleSHA256") == build
            ):
                continue
            print(f"Starting volume {index}", flush=True)
            with target.with_suffix(".log").open("w") as log:
                process = await asyncio.create_subprocess_exec(
                    sys.executable,
                    "-u",
                    str(runner),
                    args.url,
                    str(index),
                    "--output",
                    str(target),
                    stdout=log,
                    stderr=asyncio.subprocess.STDOUT,
                )
                code = await process.wait()
            if code:
                print(
                    f"Failed volume {index}, see {target.with_suffix('.log')}",
                    flush=True,
                )
                failures.append(index)
            elif json.loads(target.read_text())["bundleSHA256"] != build:
                raise RuntimeError(
                    f"Browser bundle changed during volume {index}. Restart against a fixed build."
                )
            else:
                print(f"Finished volume {index}", flush=True)

    await asyncio.gather(*(worker() for _ in range(args.workers)))
    if failures:
        raise RuntimeError(f"Failed volumes {sorted(failures)}")
    results = [
        json.loads((output / f"volume-{i:02}.json").read_text())
        for i in sorted(set(args.indices))
    ]
    totals = {
        key: round(sum(r[key] for r in results), 2)
        for key in (
            "activeSeconds",
            "fieldActiveSeconds",
            "vaultActiveSeconds",
            "indoorActiveSeconds",
            "wallSeconds",
            "inputs",
        )
    }
    summary = {
        "method": "Normal sprint, look and interaction at game speed. Each volume is seeded at its own entrance. A route planner supplies the solutions.",
        "bundleSHA256": build,
        "volumes": len(results),
        "totals": totals,
        "samples": results,
    }
    (output / "volume-timings.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=2)
    parser.add_argument(
        "--indices", type=int, nargs="+", choices=range(32), default=list(range(32))
    )
    asyncio.run(run(parser.parse_args()))
