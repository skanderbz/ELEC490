#!/usr/bin/python3
"""Launch the current FM flowgraph with Ubuntu's packaged GNU Radio."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    project = Path(__file__).resolve().parent
    flowgraph = project / "02_fm_broadcast_receiver.grc"
    environment = os.environ.copy()
    environment.pop("PYTHONPATH", None)
    environment.pop("PYTHONHOME", None)
    environment["PYTHONNOUSERSITE"] = "1"
    environment["GR_CONF_AUDIO_AUDIO_MODULE"] = "alsa"

    with TemporaryDirectory(prefix="nesdr-fm-") as output:
        compiler = subprocess.run(
            ["/usr/bin/python3", "/usr/bin/grcc", "-o", output, str(flowgraph)],
            env=environment,
        )
        if compiler.returncode:
            return compiler.returncode
        runner = Path(output) / "fm_broadcast_flowgraph.py"
        return subprocess.run(
            ["/usr/bin/python3", "-u", str(runner), *sys.argv[1:]],
            env=environment,
        ).returncode


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
