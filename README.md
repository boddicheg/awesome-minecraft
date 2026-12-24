# Minecraft Fabric 26.1

[![Minecraft Java Edition 26.1](https://img.shields.io/badge/Minecraft_Java-26.1-3C8527)](#usage)
[![Fabric Loader 0.20.1](https://img.shields.io/badge/Fabric_Loader-0.20.1-DBD0B4)](#install-fabric)
[![Java 25](https://img.shields.io/badge/Java-25-E76F00)](#usage)
[![Build from source](https://img.shields.io/badge/Build-from_source-6F42C1)](#build-from-source)

Deploy a **Minecraft Java Edition 26.1** Fabric server and build Enderman
Overhaul, JRFTL, Mowzie's Mobs, and Schematic Builder from source.

## Usage

1. **Install Fabric.** Deploy Fabric Loader 0.20.1 for Minecraft 26.1 on your
   server with Java 25. [Fabric installation](#install-fabric)
2. **Build the mod JARs.** Run the build script to collect the JARs under
   `libs/<mod-folder>/`. [Build from source](#build-from-source)
3. **Install the mods.** Copy the JARs and their Fabric dependencies into
   `/srv/nvme1/MinecraftFabric/server/mods/`, then restart the server with
   `sudo systemctl restart minecraft.service` on the server.

| Dependency | Build version | Required by |
| --- | --- | --- |
| [Fabric API](https://modrinth.com/mod/fabric-api/version/3dM0X6ou) | 0.155.3+26.1.2 | All four mods |
| [GeckoLib](https://modrinth.com/mod/geckolib/version/yUpAp23B) | 5.5 | Enderman Overhaul, Mowzie's Mobs |
| [Resourceful Lib](https://modrinth.com/mod/resourceful-lib/version/G0rgQsmz) | 4.0.2 | Enderman Overhaul |
| [Resourceful Config](https://modrinth.com/mod/resourceful-config/version/GMW14IUd) | 4.0.1 | Enderman Overhaul |
| [Forge Config API Port](https://modrinth.com/mod/forge-config-api-port/version/jUe0ucoE) | 26.1.5 | Mowzie's Mobs |
| [WorldEdit](https://modrinth.com/mod/worldedit/version/gjsLvJfW) | 7.4.3 | Schematic Builder |

## Install Fabric

The deployment script targets an existing Linux server. The server needs
`/usr/bin/python3`, `curl`, and Java 25 or newer. It expects `/srv/nvme1` to be
mounted and an existing unit at `/etc/systemd/system/minecraft.service` with no
systemd drop-ins. The SSH login needs the same password for SSH and `sudo`.

1. Install the Python dependencies from the repository root on your
   workstation. [Requirements file](fabric/requirements.txt)

   ```powershell
   python -m pip install -r .\fabric\requirements.txt
   ```

2. If this is your first connection, verify the server's SSH fingerprint before
   saving its key to `known_hosts`. [Paramiko host key documentation](https://docs.paramiko.org/en/stable/api/client.html#paramiko.client.SSHClient.load_system_host_keys)

   ```powershell
   ssh boddicheg@192.168.5.95
   ```

3. Return to your workstation and run the script from the repository root.
   Enter the SSH and `sudo` password when prompted. [Deployment script](fabric/deploy_fabric.py)

   ```powershell
   python .\fabric\deploy_fabric.py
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
