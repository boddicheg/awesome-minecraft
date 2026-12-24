#!/usr/bin/env python3
"""Deploy Fabric on the existing Minecraft host over SSH (requires Paramiko)."""

import argparse
import getpass
import os
from pathlib import Path
import re
import shlex
import socket
import subprocess
import sys
import tempfile
import time
from zipfile import BadZipFile, ZipFile


HOST = "192.168.5.95"
USER = GROUP = "boddicheg"
INSTALL_DIR = Path("/srv/nvme1/MinecraftFabric")
SERVER_DIR = INSTALL_DIR / "server"
BACKUP_DIR = INSTALL_DIR / "backup"
BUILD_DIR = Path("/home/boddicheg/minecraftFabric/build")
OLD_EULA = Path("/srv/nvme1/Minecraft/server/eula.txt")
SERVICE = "minecraft.service"
UNIT_PATH = Path("/etc/systemd/system") / SERVICE
JAVA = "/usr/bin/java"
JAVA_OPTS = (
    "-Xms4G -Xmx4G -XX:+UseG1GC -XX:+ParallelRefProcEnabled "
    "-XX:MaxGCPauseMillis=200 -XX:+UnlockExperimentalVMOptions "
    "-XX:+DisableExplicitGC -XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 "
    "-XX:G1HeapRegionSize=8M -XX:G1ReservePercent=20 -XX:G1HeapWastePercent=5 "
    "-XX:G1MixedGCCountTarget=4 -XX:InitiatingHeapOccupancyPercent=15 "
    "-XX:G1MixedGCLiveThresholdPercent=90"
)
MINECRAFT, LOADER, LAUNCHER = "26.1", "0.20.1", "1.1.2"
JAR_URL = (
    f"https://meta.fabricmc.net/v2/versions/loader/{MINECRAFT}/{LOADER}/{LAUNCHER}/server/jar"
)
JAR_NAME = f"fabric-server-mc.{MINECRAFT}-loader.{LOADER}-launcher.{LAUNCHER}.jar"
LOADER_MESSAGE = f"Loading Minecraft {MINECRAFT} with Fabric Loader {LOADER}"
UNIT = f"""[Unit]
Description=Minecraft Fabric Server
After=network.target
RequiresMountsFor={SERVER_DIR}

[Service]
User={USER}
Group={GROUP}
WorkingDirectory={SERVER_DIR}
ExecStart={JAVA} {JAVA_OPTS} -jar {SERVER_DIR / JAR_NAME} nogui
Restart=on-failure
RestartSec=10
LimitNOFILE=10000

[Install]
WantedBy=multi-user.target
""".encode()


def run(*args, check=True, cwd=None):
    return subprocess.run(
        args, check=check, cwd=cwd, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def atomic_write(path, contents, uid=0, gid=0):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temporary = Path(temp.name)
        try:
            temp.write(contents)
            temp.close()
            os.chown(temporary, uid, gid)
            temporary.chmod(0o644)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def valid_launcher(path):
    try:
        with ZipFile(path) as archive:
            manifest = archive.read("META-INF/MANIFEST.MF")
            return b"Main-Class:" in manifest and archive.testzip() is None
    except (FileNotFoundError, BadZipFile, KeyError):
        return False


def install_launcher(uid, gid):
    cached = BUILD_DIR / JAR_NAME
    if not valid_launcher(cached):
        print(f"Downloading {JAR_NAME} from Fabric Meta")
        with tempfile.TemporaryDirectory(prefix="download-", dir=BUILD_DIR) as directory:
            os.chown(directory, uid, gid)
            run("runuser", "-u", USER, "-g", GROUP, "--", "curl", "--fail", "--location",
                "--retry", "3", "--connect-timeout", "10", "--max-time", "90", "-OJ",
                JAR_URL, cwd=directory)
            downloaded = Path(directory) / JAR_NAME
            if not valid_launcher(downloaded):
                raise RuntimeError(f"Fabric Meta did not return a valid {JAR_NAME}")
            downloaded.chmod(0o644)
            downloaded.replace(cached)

    installed = SERVER_DIR / JAR_NAME
    contents = cached.read_bytes()
    if not installed.exists() or installed.read_bytes() != contents:
        atomic_write(installed, contents, uid, gid)
        return True
    return False


def eula_accepted(path):
    return path.is_file() and any(
        line.strip() == "eula=true" for line in path.read_text().splitlines()
    )


def wait_for_server(previous_invocation, timeout=240):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        state = run("systemctl", "show", SERVICE, "-p", "ActiveState", "-p", "InvocationID")
        properties = dict(line.split("=", 1) for line in state.stdout.splitlines())
        invocation = properties["InvocationID"]
        if properties["ActiveState"] == "failed":
            break
        if properties["ActiveState"] == "active" and invocation and invocation != previous_invocation:
            log = run("journalctl", "--no-pager", "-o", "cat", "--grep", r"Loading Minecraft|Done \(",
                      f"_SYSTEMD_INVOCATION_ID={invocation}", check=False).stdout
            if LOADER_MESSAGE in log and "Done (" in log:
                config = dict(line.split("=", 1) for line in
                              (SERVER_DIR / "server.properties").read_text().splitlines()
                              if "=" in line and not line.startswith("#"))
                port = int(config.get("server-port", "25565"))
                address = config.get("server-ip") or "127.0.0.1"
                try:
                    with socket.create_connection((address, port), timeout=2):
                        return port
                except OSError:
                    pass
        time.sleep(2)

    log = run("journalctl", "-u", SERVICE, "-n", "40", "--no-pager", check=False).stdout
    raise RuntimeError(f"Fabric did not reach the ready state. Recent service logs:\n{log}")


def deploy(accept_eula):
    import fcntl
    import grp
    import pwd

    with open("/run/lock/minecraft-fabric-deploy.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        uid, gid = pwd.getpwnam(USER).pw_uid, grp.getgrnam(GROUP).gr_gid
        current_unit = UNIT_PATH.read_bytes()
        service_info = run("systemctl", "show", SERVICE, "-p", "FragmentPath", "-p", "DropInPaths")
        if service_info.stdout.splitlines() != [f"FragmentPath={UNIT_PATH}", "DropInPaths="]:
            raise RuntimeError(f"Unexpected systemd unit configuration:\n{service_info.stdout}")
        old_active = run("systemctl", "is-active", "--quiet", SERVICE, check=False).returncode == 0
        previous_invocation = run("systemctl", "show", SERVICE, "-p", "InvocationID", "--value").stdout.strip()
        java_version = run("runuser", "-u", USER, "-g", GROUP, "--", JAVA, *JAVA_OPTS.split(), "-version")
        match = re.search(r'version "(\d+)', java_version.stdout)
        if not match or int(match[1]) < 25:
            raise RuntimeError(f"Minecraft {MINECRAFT} requires Java 25 or newer:\n{java_version.stdout}")
        print(java_version.stdout.splitlines()[0])

        fabric_eula = SERVER_DIR / "eula.txt"
        if not (accept_eula or eula_accepted(fabric_eula) or eula_accepted(OLD_EULA)):
            raise RuntimeError("Minecraft requires EULA acceptance. See https://aka.ms/MinecraftEULA "
                               "and rerun with --accept-eula if you agree.")
        if not os.path.ismount(INSTALL_DIR.parent):
            raise RuntimeError(f"Expected the Minecraft disk to be mounted at {INSTALL_DIR.parent}")
        run("install", "-d", "-o", USER, "-g", GROUP, "-m", "0755",
            INSTALL_DIR, SERVER_DIR, BACKUP_DIR, BUILD_DIR.parent, BUILD_DIR)
        if not eula_accepted(fabric_eula):
            atomic_write(fabric_eula, b"eula=true\n", uid, gid)
        launcher_changed = install_launcher(uid, gid)

        unit_changed = current_unit != UNIT
        if unit_changed:
            with tempfile.TemporaryDirectory(prefix="minecraft-fabric-unit-") as directory:
                candidate = Path(directory) / SERVICE
                candidate.write_bytes(UNIT)
                run("systemd-analyze", "verify", candidate)
            with tempfile.NamedTemporaryFile(dir=BACKUP_DIR, prefix=f"{SERVICE}.pre-fabric-",
                                             delete=False) as backup:
                backup.write(current_unit)
                os.fchown(backup.fileno(), uid, gid)
            print(f"Saved the previous service definition to {backup.name}")

        if unit_changed or launcher_changed or not old_active:
            print(f"Starting Fabric through {SERVICE}")
            try:
                if unit_changed:
                    atomic_write(UNIT_PATH, UNIT)
                    run("systemctl", "daemon-reload")
                run("systemctl", "restart", SERVICE)
                port = wait_for_server(previous_invocation)
            except (Exception, KeyboardInterrupt):
                if unit_changed:
                    print("Restoring the previous service definition")
                    atomic_write(UNIT_PATH, current_unit)
                    run("systemctl", "daemon-reload")
                    action = "restart" if old_active else "stop"
                    run("systemctl", action, SERVICE)
                raise
        else:
            port = wait_for_server(previous_invocation="", timeout=10)

        boot_state = run("systemctl", "is-enabled", SERVICE, check=False).stdout.strip()
        print(f"Fabric Loader {LOADER} is ready on Minecraft {MINECRAFT}, TCP port {port} "
              f"({SERVICE} is active and {boot_state} at boot).")


def deploy_over_ssh(args):
    import paramiko

    password = sys.stdin.readline().rstrip("\r\n") if args.password_stdin else getpass.getpass(
        f"SSH and sudo password for {USER}@{HOST}: "
    )
    if not password:
        raise RuntimeError("A password is required")

    source = Path(__file__).read_text(encoding="utf-8")
    command = ["sudo", "-S", "-p", "", "--", "/usr/bin/python3", "-u", "-c", source, "--on-server"]
    if args.accept_eula:
        command.append("--accept-eula")
    with paramiko.SSHClient() as client:
        client.load_system_host_keys()
        client.connect(HOST, username=USER, password=password, allow_agent=False,
                       look_for_keys=False, timeout=10, auth_timeout=10)
        stdin, stdout, _ = client.exec_command(shlex.join(command))
        stdout.channel.set_combine_stderr(True)
        stdin.write(password + "\n")
        stdin.channel.shutdown_write()
        for line in stdout:
            print(line.rstrip("\n"), flush=True)
        return stdout.channel.recv_exit_status()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accept-eula", action="store_true",
                        help="Accept the Minecraft EULA when no existing acceptance is available")
    parser.add_argument("--password-stdin", action="store_true",
                        help="Read the SSH and sudo password from standard input")
    parser.add_argument("--on-server", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.on_server:
            deploy(args.accept_eula)
            return 0
        return deploy_over_ssh(args)
    except subprocess.CalledProcessError as exc:
        print(f"Deployment failed: {exc}\n{exc.stdout}", file=sys.stderr)
    except Exception as exc:
        print(f"Deployment failed: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
