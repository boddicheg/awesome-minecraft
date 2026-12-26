# Minecraft Fabric 26.1

[![Minecraft Java Edition 26.1](https://img.shields.io/badge/Minecraft_Java-26.1-3C8527)](#usage)
[![Fabric Loader 0.20.1](https://img.shields.io/badge/Fabric_Loader-0.20.1-DBD0B4)](#install-fabric)
[![Java 25](https://img.shields.io/badge/Java-25-E76F00)](#usage)
[![Build from source](https://img.shields.io/badge/Build-from_source-6F42C1)](#build-from-source)

Set up a **Minecraft Java Edition 26.1** Fabric server and client with the mods
from `libs/`, including Waystones. Build Enderman Overhaul, JRFTL, Mowzie's
Mobs, and Schematic Builder from source when you need to rebuild their JARs.

## Usage

1. **Install Fabric.** Use Minecraft 26.1, Fabric Loader 0.20.1, and Java 25
   on the client and server. [Server deployment](#install-fabric)
2. **Prepare the mod JARs.** The mod collection is in `libs/`. To populate
   `libs/Waystones/`, run the Waystones installer in library mode. To rebuild
   the source mods, run `build-mods.ps1`. [Waystones library](#populate-the-waystones-library)
   · [Build from source](#build-from-source)
3. **Install the mods.** Put the JARs and their dependencies directly in the
   appropriate `mods/` folder, using one copy of each dependency. Copy
   server-compatible mods to `/srv/nvme1/MinecraftFabric/server/mods/` and
   client-compatible mods to the Fabric client's `mods/` folder.
   [Waystones client and server setup](#install-on-the-client-and-server)
4. **Load the mods.** Relaunch Minecraft on the client and run
   `sudo systemctl restart minecraft.service` on the server.

| Dependency | Build version | Required by |
| --- | --- | --- |
| [Fabric API](https://modrinth.com/mod/fabric-api/version/3dM0X6ou) | 0.155.3+26.1.2 | All four source mods and Waystones |
| [GeckoLib](https://modrinth.com/mod/geckolib/version/yUpAp23B) | 5.5 | Enderman Overhaul, Mowzie's Mobs |
| [Resourceful Lib](https://modrinth.com/mod/resourceful-lib/version/G0rgQsmz) | 4.0.2 | Enderman Overhaul |
| [Resourceful Config](https://modrinth.com/mod/resourceful-config/version/GMW14IUd) | 4.0.1 | Enderman Overhaul |
| [Forge Config API Port](https://modrinth.com/mod/forge-config-api-port/version/jUe0ucoE) | 26.1.5 | Mowzie's Mobs |
| [WorldEdit](https://modrinth.com/mod/worldedit/version/gjsLvJfW) | 7.4.3 | Schematic Builder |

## Mods

These are the standalone mods available under `libs/`. Release links match the
JARs in the collection. [Library setup for Waystones](#populate-the-waystones-library)

| Mod | Release or project |
| --- | --- |
| Accessories (Unofficial 26.x Port) | [Modrinth](https://modrinth.com/mod/accessories-unofficial-fabric-port/version/qQDTSjLV) |
| AppleSkin | [Modrinth](https://modrinth.com/mod/appleskin/version/zLlqqiTA) |
| Artifacts | [Modrinth](https://modrinth.com/mod/artifacts/version/RAHdA2ed) |
| Backpacked | [CurseForge](https://www.curseforge.com/minecraft/mc-mods/backpacked/files/7866692) |
| Better Snowball | [Modrinth](https://modrinth.com/mod/better-snowball/version/cHgEENI7) |
| ChoiceTheorem's Overhauled Village | [Modrinth](https://modrinth.com/mod/ct-overhaul-village/version/fCld3sEH) |
| Concurrent Chunk Management Engine | [Modrinth](https://modrinth.com/mod/c2me-fabric/version/tKXPZtpT) |
| Distant Horizons | [Modrinth](https://modrinth.com/mod/distanthorizons/version/QHxoccsN) |
| Dungeons and Taverns | [Modrinth](https://modrinth.com/mod/dungeons-and-taverns/version/Su1qplQ7) |
| Dungeons and Taverns Ancient City Overhaul | [Modrinth](https://modrinth.com/mod/dungeons-and-taverns-ancient-city-overhaul/version/qlqjG40V) |
| Dungeons and Taverns Stronghold Overhaul | [Modrinth](https://modrinth.com/mod/dungeons-and-taverns-stronghold-overhaul/version/PhiBm7he) |
| Enderman Overhaul | [Upstream on Modrinth](https://modrinth.com/mod/enderman-overhaul) · [Fabric 26.1 fork](https://github.com/boddicheg/Enderman-Overhaul/releases/tag/v2.0.3-fabric-26.1) |
| Enderscape | [Modrinth](https://modrinth.com/mod/enderscape/version/N7HhWOxJ) |
| FallingTree | [Modrinth](https://modrinth.com/mod/fallingtree/version/E3qS6Mdl) |
| FerriteCore | [Modrinth](https://modrinth.com/mod/ferrite-core/version/d5ddUdiB) |
| Goblin Traders | [CurseForge](https://www.curseforge.com/minecraft/mc-mods/goblin-traders/files/7843667) |
| Incendium | [Modrinth](https://modrinth.com/mod/incendium/version/dmD183NM) |
| JRFTL | [Upstream on Modrinth](https://modrinth.com/mod/jrftl) · [Fabric 26.1 fork](https://github.com/boddicheg/JRFTL/releases/tag/v1.10.0-fabric-26.1) |
| Lithium | [Modrinth](https://modrinth.com/mod/lithium/version/Oqq8TOAV) |
| MoogsEndStructures | [Modrinth](https://modrinth.com/mod/mes-moogs-end-structures/version/S7bUhX4n) |
| Mowzie's Mobs | [Upstream on Modrinth](https://modrinth.com/mod/mowzies-mobs) · [Fabric 26.1 fork](https://github.com/boddicheg/MowziesMobs/releases/tag/v1.9.0-fabric-26.1) |
| Particle Rain (client-only) | [Modrinth](https://modrinth.com/mod/particle-rain/version/wV2mmo30) |
| Schematic Builder | [Fabric 26.1 release on GitHub](https://github.com/boddicheg/Schematic-Builder/releases/tag/v1.0.0-fabric-26.1) |
| Simple Voice Chat | [Modrinth](https://modrinth.com/mod/simple-voice-chat/version/PVub6ooe) |
| Structory | [Modrinth](https://modrinth.com/mod/structory/version/TUbwu7eG) |
| Towns and Towers | [Modrinth](https://modrinth.com/datapack/towns-and-towers/version/eN3WLQ3P) |
| Trek | [Modrinth](https://modrinth.com/mod/trek/version/OYbFzi8L) |
| Trinkets Updated | [Modrinth](https://modrinth.com/mod/trinkets-updated/version/XkGsalta) |
| Veinminer | [Modrinth](https://modrinth.com/mod/veinminer/version/h4Z7xAL0) |
| Waystones | [Modrinth](https://modrinth.com/mod/waystones/version/oCv3D6bm) |

## Install Waystones

Install Waystones, Balm, Shogi, and Fabric API on the server and on every client
that joins it. The [installer](fabric/install_waystones.py) downloads the pinned
Waystones, Balm, and Shogi JARs from Modrinth and verifies their SHA-512 checksums.

| Mod | Version |
| --- | --- |
| Waystones | [26.1.2.19](https://modrinth.com/mod/waystones/version/oCv3D6bm) |
| Balm | [26.1.2.16](https://modrinth.com/mod/balm/version/sJqLDx6z) |
| Shogi | [26.1.2.12](https://modrinth.com/mod/shogi/version/u9XumgCL) |
| Fabric API | [0.155.3+26.1.2](https://modrinth.com/mod/fabric-api/version/3dM0X6ou) |

### Populate the Waystones library

Run the installer from the repository root to place Waystones in
`libs/Waystones/` and Balm and Shogi in `libs/Waystones/dependencies/` alongside
the checked-in Fabric API. The downloaded JARs stay local under the
[publisher's redistribution terms](https://mods.twelveiterations.com/permissions).

```powershell
py -3 .\fabric\install_waystones.py --library .\libs\Waystones
```

### Install on the client and server

If you populated the library, copy all four JARs directly into each `mods/`
folder. You can also use the installer to download Waystones, Balm, and Shogi
directly into a `mods/` folder. For that method, make sure
`fabric-api-0.155.3+26.1.2.jar` from `libs/Waystones/dependencies/` is already
in the target folder.

On Windows, run the following command from the repository root for the default
launcher directory. If the Fabric profile specifies a custom game directory,
use its `mods/` folder. Relaunch Minecraft after installing the JARs.

```powershell
py -3 .\fabric\install_waystones.py "$env:APPDATA\.minecraft\mods"
```

On the server, run the following commands from the repository checkout as the
Minecraft service user. Confirm that `minecraft.service` reports `active` after
the restart.

```sh
python3 fabric/install_waystones.py /srv/nvme1/MinecraftFabric/server/mods
sudo systemctl restart minecraft.service
systemctl is-active minecraft.service
```

## Install Fabric

The deployment script targets an existing Linux server. The server needs
`/usr/bin/python3`, `curl`, and Java 25 or newer. It expects `/srv/nvme1` to be
mounted and an existing unit at `/etc/systemd/system/minecraft.service` with no
systemd drop-ins. The SSH login needs the same password for SSH and `sudo`.

1. Install the Python dependencies from the repository root on your
   workstation. [Requirements file](fabric/requirements.txt)

   ```powershell
   py -3 -m pip install -r .\fabric\requirements.txt
   ```

2. If this is your first connection, verify the server's SSH fingerprint before
   saving its key to `known_hosts`. [Paramiko host key documentation](https://docs.paramiko.org/en/stable/api/client.html#paramiko.client.SSHClient.load_system_host_keys)

   ```powershell
   ssh boddicheg@192.168.5.95
   ```

3. Return to your workstation and run the script from the repository root.
   Enter the SSH and `sudo` password when prompted. [Deployment script](fabric/deploy_fabric.py)

   ```powershell
   py -3 .\fabric\deploy_fabric.py
   ```

The script installs the Fabric launcher and restarts the service if the launcher
or unit changes or if the service is inactive. It checks the systemd journal and
the Minecraft TCP port before reporting readiness.

## Build from source

Initialize the submodules and run the build script from the repository root in
PowerShell with JDK 25. [Build script](build-mods.ps1)

```powershell
git submodule update --init --recursive
.\build-mods.ps1 -JavaHome 'C:\path\to\jdk-25'
```

Omit `-JavaHome` if `JAVA_HOME` or `PATH` already points to JDK 25. The output
folder names match the project folders under `mods/`.

## Deployment reference

### Command-line arguments

| Argument | Effect |
| --- | --- |
| `--help` | Shows the available options without connecting. |
| `--accept-eula` | Records acceptance if the Fabric installation has no accepted EULA. The script can also carry over an existing acceptance from the old server. Use this flag only after agreeing to the terms. [Minecraft EULA](https://aka.ms/MinecraftEULA) |
| `--password-stdin` | Reads the SSH and `sudo` password from the first line of standard input for automated runs. |
| `--on-server` | Internal flag passed by the script when it runs on the server through `sudo`. |

### SSH settings and remote paths

Edit the constants at the top of the script to change the target login, remote
paths, or versions. [Deployment settings](fabric/deploy_fabric.py#L18)

| Setting | Default | Purpose |
| --- | --- | --- |
| `HOST` | `192.168.5.95` | SSH hostname or IP address. The script uses port `22`. |
| `USER` | `boddicheg` | SSH login, systemd service user, and owner of the launcher and server files created by the script. |
| `GROUP` | `boddicheg` | Linux group for the service and server files created by the script. |
| `INSTALL_DIR` | `/srv/nvme1/MinecraftFabric` | Installation root. Its parent must be a mount point. |
| `SERVER_DIR` | `INSTALL_DIR / "server"` | Service working directory and location of the launcher, server configuration, and world data. |
| `BACKUP_DIR` | `INSTALL_DIR / "backup"` | Stores copies of the previous systemd unit when the script replaces it. |
| `BUILD_DIR` | `/home/boddicheg/minecraftFabric/build` | Remote cache for the downloaded Fabric launcher. Update this path if you change users. |
| `OLD_EULA` | `/srv/nvme1/Minecraft/server/eula.txt` | Existing EULA acceptance file the script can reuse. |
| `SERVICE` and `UNIT_PATH` | `minecraft.service` and `/etc/systemd/system/minecraft.service` | Service name and expected unit file path. |
| `JAVA` and `JAVA_OPTS` | `/usr/bin/java` and a 4 GiB heap with G1 GC settings | Java executable and JVM options used by the service. |
| `MINECRAFT`, `LOADER`, and `LAUNCHER` | `26.1`, `0.20.1`, and `1.1.2` | Pinned versions used to construct the Fabric Meta download URL. |
