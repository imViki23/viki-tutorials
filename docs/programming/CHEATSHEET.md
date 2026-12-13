## C

- Compile C code - `gcc -o output_file_path input_file.c`

## Java

- `ps -ef | grep java` - To list all java process

### JVM options

- `-Xms512M` - Minimum memory needed for Heap
- `-Xmx512M` - Maximum memory needed for Heap
- `-XX:NewRatio=2` - Sets the ratio between Young and Old Generation. A ratio of 2 means Young:Old is 1:2 (Young Gen is 33% of total heap).
- `-XX:SurvivorRatio=8` - Sets the ratio between Eden and a single Survivor space (e.g., 8 means Eden is 8x the size of S0/S1).
- `-XX:MaxTenuringThreshold=15` - Sets the maximum age before an object is promoted to the Old Generation.
- `-XX:+HeapDumpOnOutOfMemoryError` - Creates heap profile file when there is OOM crash.

## Docker

- `docker compose up` - Run docker compose file.
- `docker compose down` - Bring down all instances of docker.
- `docker compose down -v` - Remove the entire docker instances with its volume.

## Ubuntu

|Task|Command|
|----|-------|
|Restart shell|`exec "$SHELL"`|

## Powershell

|Task|Command|
|----|-------|
|Get environment variable|`$env:${ENV_NAME}`|
|Set environment variable|`$env:${ENV_NAME} = "${ENV_VALUE}"`|
|Add path to environment variable|`$env:PATH += ";C:\path"`|
|Get Clipboard|`Get-Clipboard` or `gcb`|
|Set Clipboard|`Set-Clipboard` or `scb`|

### Python uv

| Task | Command | Notes |
| :--- | :--- | :--- |
| List Python versions | `uv python list` | Shows installed and available Python versions |
| Install Python version | `uv python install 3.12` | Downloads and installs Python 3.12 |
| Uninstall Python version | `uv python uninstall 3.12` | Removes Python 3.12 managed by `uv` |
| Pin Python globally | `uv python pin 3.12 --global` | Sets default Python version globally |
| Run script | `uv run <script>` | Runs inside the project environment |
| Open python CLI | `uv run python`<br>`uv run --python 3.13 python` | Open python shell |
| Check Python version | `uv run python --version` | Checks version in the `uv`-managed environment |
| Initialize project | `uv init` | Creates `pyproject.toml` and starter files in current directory |
| Create virtual environment | `uv venv --python 3.12` | Creates `.venv` (specify `--python 3.12` for a specific version) |
| Add dependency | `uv add <pkg>` | Installs to `.venv` and updates `pyproject.toml` and `uv.lock` |
| Add dev dependency | `uv add --dev pytest` | Adds `pytest` to dev dependencies and updates lockfile |
| Remove dependency | `uv remove <pkg>` | Removes package from `.venv` and updates `pyproject.toml` |
| Sync environment | `uv sync` | Installs/syncs `.venv` from `pyproject.toml` and `uv.lock` |
