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

- `exec "$SHELL"` - Restart shell

## Powershell

|Task|Command|
|----|-------|
|Get environment variable|`$env:${ENV_NAME}`|
|Set environment variable|`$env:${ENV_NAME} = "${ENV_VALUE}"`|
|Add path to environment variable|`$env:PATH += ";C:\path"`|
|List files and folders|`ls`|
|View file content|`cat ${FILE}`|
|Create new file|`ni ${FILE_NAME}`<br>`New-Item -Path "C:\Path\To\NewFolder\file.txt" -ItemType File`|
|Create new folder|`mkdir ${FOLDER_NAME}`<br>`New-Item -Path ${FOLDER_NAME} -ItemType Directory`|
|Rename file or folder|`ren ${OLD_ITEM_NAME} ${NEW_ITEM_NAME}`<br>`Rename-Item -Path "C:\Path\To\OldFolder" -NewName "NewFolder"`|
|Move file or folder|`mv ${OLD_ITEM} ${NEW_ITEM_PATH}`|
|Copy file or folder|`cp ${OLD_ITEM} ${NEW_ITEM_PATH}`|
|Remove file or folder|`rm ${OLD_ITEM} ${NEW_ITEM_PATH}`<br>`-Recurse -Force` remove recursively with force|
|Get Clipboard|`Get-Clipboard` or `gcb`|
|Set Clipboard|`Set-Clipboard` or `scb`|

### Python uv

- `uv python list` - To list all installed python versions using uv
- `uv python install 3.12` - To install python version 3.12 using uv
- `uv python uninstall 3.12` - To uninstall python version 3.12
- `uv python pin 3.12 --global` - To pin python version 3.12 globally
- `uv run ${script}` - To run a script using uv
- `uv run python --version` - To check the python version using uv
- `uv init` - Initializes uv in the current directory
- `uv venv` - Creates a virtual environment using python version 3.12
- `uv add ${pkg}` - Installs to .venv and updates pyproject.toml + uv.lock
- `uv add --dev pytest` - Installs to .venv and updates pyproject.toml + uv.lock as dev dependency
- `uv remove ${pkg}` - Removes from .venv and updates pyproject.toml
- `uv sync` - Recreates .venv from .python-version and uv.lock
