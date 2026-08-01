"""Build Rust bus_loop_logic and link it (host/native PIO envs only)."""

Import("env")

import os
import subprocess
from pathlib import Path

# Cross-linking a host staticlib into AVR/Arm PIO envs is wrong.
# MCU products should: cargo build --target thumbv7em-none-eabihf (etc.) then link.
env_name = env["PIOENV"]
if not env_name.startswith("native"):
    print(f"bus_loop: skip Rust host link for env={env_name} (use cross-target in product repo)")
    Return()

project_dir = Path(env["PROJECT_DIR"])
logic_dir = project_dir / "logic"
manifest = logic_dir / "Cargo.toml"
target_dir = logic_dir / "target"

cargo_env = os.environ.copy()
cargo_env["CARGO_TARGET_DIR"] = str(target_dir)

print("bus_loop: cargo build -p bus_loop_logic --release")
subprocess.check_call(
    ["cargo", "build", "--release", "--manifest-path", str(manifest)],
    cwd=str(logic_dir),
    env=cargo_env,
)

release_dir = target_dir / "release"
candidates = [
    release_dir / "bus_loop_logic.lib",
    release_dir / "libbus_loop_logic.a",
    release_dir / "bus_loop_logic.a",
]
static_lib = next((path for path in candidates if path.is_file()), None)
if static_lib is None:
    raise FileNotFoundError(
        f"Rust staticlib not found under {release_dir} "
        f"(tried {[path.name for path in candidates]})"
    )

env.Append(LINKFLAGS=[str(static_lib)])
print(f"bus_loop: linking {static_lib}")
