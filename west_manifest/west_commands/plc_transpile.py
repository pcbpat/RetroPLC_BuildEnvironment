"""West extension for the RetroPLC Structured Text compiler."""
import os
import subprocess
from pathlib import Path

from west.commands import WestCommand


class PlcTranspile(WestCommand):
    def __init__(self):
        super().__init__(
            "plc-transpile",
            "Transpile a RetroPLC project",
            "Generate C++ sources and debug symbols from ProjectFiles/.",
        )

    def do_add_parser(self, parser_adder):
        parser = parser_adder.add_parser(
            self.name, help=self.help, description=self.description
        )
        parser.add_argument("project", type=Path, help="RetroPLC project directory (absolute path recommended)")
        return parser

    def do_run(self, args, unknown):
        project = args.project.expanduser().resolve()
        root = os.environ.get("PIXI_PROJECT_ROOT")
        if not root:
            self.die("Pixi environment is not activated.")

        node = os.environ.get("NODE_EXECUTABLE")
        strucpp_home = os.environ.get("STRUCPP_HOME")
        for name, value in (("NODE_EXECUTABLE", node), ("STRUCPP_HOME", strucpp_home)):
            if not value:
                self.die(f"{name} is not set. Supply an absolute path.")
            if not Path(value).is_absolute():
                self.die(f"{name} must be an absolute path: {value}")

        node = Path(node)
        if not node.is_file() or not os.access(node, os.X_OK):
            self.die(f"NODE_EXECUTABLE is not an executable file: {node}")
        strucpp = Path(strucpp_home)
        for file in ("package.json", "package-lock.json", "node_modules/strucpp/package.json"):
            if not (strucpp / file).is_file():
                self.die(f"Invalid STRUCPP_HOME. Required file not found: {strucpp / file}")

        script = Path(root).resolve() / "scripts" / "generate-strucpp-debug.mjs"
        source = project / "ProjectFiles"
        output = project / "Build" / "Generated"

        if not source.is_dir():
            self.die(f"Source directory not found: {source}")
        if not script.is_file():
            self.die(f"Compiler helper not found: {script}")
        if output.resolve().is_relative_to(source.resolve()) or source.resolve().is_relative_to(output.resolve()):
            self.die("Source and generated output directories must not overlap.")

        self.inf(f"Source: {source}")
        self.inf(f"Output: {output}")
        try:
            subprocess.run(
                [str(node), str(script), str(output), str(source)],
                cwd=project,
                check=True,
            )
        except subprocess.CalledProcessError as exc:
            self.die(f"Transpilation failed: exit code {exc.returncode}")
        except OSError as exc:
            self.die(f"Could not execute compiler helper: {exc}")
        self.inf("PLC transpilation successful.")
