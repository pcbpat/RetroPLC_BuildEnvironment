# RetroPLC Build Environment

RetroPLC BuildEnvironment compiles IEC 61131-3 Structured Text into firmware for the Arduino Opta. Pixi manages the firmware build tools, and West provisions the Zephyr workspace and ARM SDK. The backend uses an externally supplied Node.js executable and STruCpp installation for both standalone CLI use and OneWare.RetroPLC integration.

## Components

| Component | Purpose |
| --- | --- |
| [Pixi](https://pixi.sh/) | Host dependency management and task execution |
| [West](https://docs.zephyrproject.org/latest/develop/west/index.html) | Zephyr workspace and repository management |
| [Zephyr](https://www.zephyrproject.org/) | Embedded operating system and firmware build system |
| Zephyr SDK | ARM cross-compilation toolchain |
| [STruCpp](https://github.com/Autonomy-Logic/STruCpp) | Externally provisioned Structured Text compiler |
| [RetroPLC Runtime](https://github.com/pcbpat/RetroPLC_Runtime) | PLC execution environment and device firmware |

## Prerequisites

- Linux x86-64 (`linux-64` is the currently configured Pixi platform).
- Git and [Pixi](https://pixi.sh/latest/installation/) available on the host.
- Internet access for the initial setup, including GitHub and conda-forge downloads.
- Sufficient disk space for Zephyr, its modules, the SDK and build artifacts.

Pixi installs Python, West, CMake, Ninja and the other firmware build dependencies. Supply a working Node.js executable and a shared npm installation of STruCpp v0.8.1 to transpile PLC projects.

## Getting started

```bash
git clone https://github.com/pcbpat/RetroPLC_BuildEnvironment.git
cd RetroPLC_BuildEnvironment
pixi run setup
```

The setup task provisions the West workspace, downloads the Runtime and its Zephyr dependencies, and installs the ARM Zephyr SDK.

Verify the installation:

```bash
pixi run verify-workspace
pixi run sdk-verify
pixi run west list
```

## External compiler configuration

Install the shared npm dependencies in the directory containing the STruCpp
`package.json` and `package-lock.json` by running `npm ci` there. For standalone
use, export both absolute paths before invoking the PLC build commands.

```bash
export NODE_EXECUTABLE="/path/to/Node Tools/bin/node"
export STRUCPP_HOME="/path/to/Shared STruCpp"
```

`NODE_EXECUTABLE` names the executable file. `STRUCPP_HOME` names the installation
root containing both npm manifests and `node_modules/strucpp/`. Quoted paths can
contain spaces.

## OneWare.RetroPLC integration

The extension can include BuildEnvironment as a Git submodule. Provision Node.js
through OneWare Studio's `NodeJS` NativeTool package and install the locked npm
dependencies in the extension's `STruCpp/` directory. Pass the selected Node.js
executable and shared installation root as `NODE_EXECUTABLE` and `STRUCPP_HOME`
in the environment of the Pixi process. Run the same Pixi tasks from the
submodule that are used for standalone CLI builds.

The extension owns `LanguageServer/language-server.mjs` and its lifecycle. The
migrated launcher uses a bare STruCpp import. When launching it from the sibling
`LanguageServer/` directory, the extension needs to resolve that import against
the shared `STruCpp/` installation.

## Build a PLC project

A PLC project contains its Structured Text sources in a `ProjectFiles/` directory, including the PLC configuration and task declarations required by the Runtime.

```text
MyPLCProject/
└── ProjectFiles/
    ├── Main.st
    └── Configuration1.st
```

Build the project using its absolute path. Use a project path without spaces
for firmware builds because the current Zephyr toolchain splits paths containing
spaces when passing generated headers to the compiler.

```bash
pixi run west plc-build /path/to/MyPLCProject
```

The build command first transpiles Structured Text into C++ and generates debug metadata. It then invokes the Zephyr build system with the generated sources and the RetroPLC Runtime.

```text
MyPLCProject/
├── ProjectFiles/
└── Build/
    ├── Generated/
    │   ├── ...                  # Generated C++ and header files
    │   ├── generated.hpp
    │   ├── generated_debug.cpp
    │   └── debug_map.json
    └── Zephyr/                  # Zephyr sysbuild output
```

The supported target is `arduino_opta/stm32h747xx/m7`. The signed application image is normally located at:

```text
Build/Zephyr/app/zephyr/zephyr.signed.bin
```

To generate C++ and debug metadata without compiling firmware:

```bash
pixi run west plc-transpile /path/to/MyPLCProject
```

To build the Runtime independently of a PLC project:

```bash
pixi run build-runtime
```

Runtime-only build output is written to `build/runtime/` inside the build environment.

## Available commands

Run commands from the BuildEnvironment repository root.

| Command | Description |
| --- | --- |
| `pixi run setup` | Provision the West workspace and Zephyr SDK |
| `pixi run init-workspace` | Initialize local West configuration |
| `pixi run setup-workspace` | Initialize and update West-managed repositories |
| `pixi run update-modules` | Update repositories according to the manifest |
| `pixi run verify-workspace` | Verify workspace root and manifest configuration |
| `pixi run setup-zephyr` | Provision repositories and the SDK |
| `pixi run setup-sdk` | Install and verify the SDK |
| `pixi run sdk-install` | Install the local ARM Zephyr SDK |
| `pixi run sdk-verify` | Verify SDK version and compiler location |
| `pixi run sdk-list` | List SDK installations detected by West |
| `pixi run west --help` | Access West and registered extensions |
| `pixi run west plc-transpile <project>` | Generate C++ and debug metadata |
| `pixi run west plc-build <project>` | Transpile and build PLC firmware |
| `pixi run west plc-rebuild <project>` | Transpile and perform a pristine firmware build |
| `pixi run west plc-clean <project>` | Clean generated PLC build artifacts |
| `pixi run west plc-upload <project> --serial <port>` | Upload firmware over SMP |
| `pixi run west plc-verify <project> --serial <port>` | Compare the active firmware with the local image |
| `pixi run west plc-debug <project> --serial <port>` | Read online variables over SMP |
| `pixi run build-runtime` | Build the standalone Runtime |

## Repository structure

```text
RetroPLC_BuildEnvironment/
├── .gitattributes
├── .gitignore
├── README.md
├── pixi.toml                    # Host dependencies and tasks
├── pixi.lock                    # Locked host dependencies
├── scripts/
│   ├── environment.py           # Paths and subprocess isolation
│   ├── workspace.py             # Workspace and SDK provisioning
│   └── generate-strucpp-debug.mjs
├── west_manifest/
│   ├── west.yml                 # Parent West manifest
│   ├── west-commands.yml        # Custom West command declarations
│   ├── west_libs.zip
│   └── west_commands/
│       ├── plc_build.py
│       ├── plc_clean.py
│       ├── plc_device.py
│       └── plc_transpile.py
├── .west/                       # Generated workspace configuration
├── .pixi/                       # Pixi-managed host tools
├── .home/                       # Private subprocess configuration
├── workspace/                  # West-managed repositories
│   ├── retroplc-runtime/
│   ├── zephyr/
│   ├── modules/
│   └── bootloader/
├── sdk/                        # Local Zephyr SDK
├── cache/                      # Local package caches
└── build/                      # Runtime-only build output
```

Generated directories and installed dependencies are excluded from version control.

## Workspace management

The parent manifest in `west_manifest/west.yml` imports the RetroPLC Runtime manifest. The Runtime defines its Zephyr revision and required modules, while `path-prefix: workspace` places managed repositories below `workspace/`.

The environment initializes `.west/config` using West's Python configuration API (`Configuration.set()`), rather than invoking `west init`. This avoids the native initialization restriction when the installation is located beneath an existing West workspace. The manifest and custom commands are used directly from their source directory without copying them.

The provisioning scripts verify the workspace root and configuration paths before managed West operations. Existing incompatible local configuration is rejected rather than silently overwritten. Managed subprocesses use a private home directory and explicit toolchain/configuration paths to reduce interference from system installations.

The current layout places `.west/` alongside the Git repository. This is a nonstandard West topology; compatibility should be checked before upgrading West. The initialization workaround uses public West APIs, but nested initialization is not a native `west init` feature.

## Dependency updates and reproducibility

- `pixi.lock` locks the host environment.
- The extension’s `STruCpp/package-lock.json` locks STruCpp v0.8.1 and its npm dependencies. Standalone installations should use the same manifests.
- The Runtime manifest controls Zephyr and its imported module revisions.
- The parent manifest currently tracks the Runtime's `main` branch. Pin it to a commit or release tag for reproducible firmware builds.

To update West-managed repositories:

```bash
pixi run update-modules
```

For a complete setup or after changing dependency definitions, rerun `pixi run setup`. Review and commit intentional lockfile changes when updating dependencies.

## Troubleshooting

**Old workspace metadata detected:** Earlier versions stored `.west/` under `workspace/`. Back up that directory before provisioning the current layout:

```bash
mv workspace workspace.backup
pixi run setup-workspace
```

Choose another backup name if `workspace.backup` already exists.

**Unexpected workspace or configuration:** Run `pixi run verify-workspace` from the repository root. Check that `.west/config` references `west_manifest` and that no obsolete `workspace/.west/` exists. Do not delete unrelated West workspaces elsewhere on the host.

**External SDK detected:** SDK provisioning deliberately rejects a detected SDK outside the configured local SDK directory. Review the detected SDK registration before retrying; do not remove an unrelated SDK indiscriminately.

**Missing custom West commands:** Check that `west_manifest/west-commands.yml` and its referenced Python extension files are present, then run `pixi run setup-workspace` and `pixi run west --help`.

PLC commands emit NDJSON events on stdout. Build output and diagnostics go to stderr. Use the process exit code and terminal event to determine success or failure.
