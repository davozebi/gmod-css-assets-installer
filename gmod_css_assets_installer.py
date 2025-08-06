from pathlib import Path
import shutil
import subprocess
import sys
import textwrap
import time
import urllib.request

import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

if getattr(sys, "frozen", False):
    base_dir = sys._MEIPASS
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

from pygame import mixer
import vdf

import winreg


STEAMCMD_URL = "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip"

temp_dir = fr"{Path.cwd()}\GMod CSS Assets Installer Working Directory"
css_server_dir = fr"{temp_dir}\css_server"


def load_sound(sound):
    mixer.music.load(os.path.join(base_dir, "sounds", sound))


def play_sound(sound):
    load_sound(sound)
    mixer.music.play()


def success():
    play_sound("success.mp3")
    time.sleep(0.5)
    print("Installation SUCCESS!")
    time.sleep(1.3)


def rmdir(path):
    if Path(path).is_dir():
        shutil.rmtree(path)


def mkdir(path):
    rmdir(path)
    Path(path).mkdir()


def err(reason):
    play_sound("fail.mp3")
    print(f"FAIL.\nReason: {reason}")
    rmdir(temp_dir)
    time.sleep(1.5)
    sys.exit()


def download_assets():
    mkdir(temp_dir)
    steamcmd_zip = fr"{temp_dir}\steamcmd.zip"

    try:
        with (
            urllib.request.urlopen(STEAMCMD_URL) as response,
            open(steamcmd_zip, "wb") as out_file
        ):
            shutil.copyfileobj(response, out_file)
    except urllib.error.HTTPError as e:
        err(
            textwrap.dedent(f"""\
                SteamCMD download FAIL.
                {e.code} {e.reason}"""
            )
        )
    except urllib.error.URLError:
        err(
            textwrap.dedent("""\
                SteamCMD download FAIL.
                Make sure you're connected to the internet."""
            )
        )

    steamcmd_dir = f"{temp_dir}\\steamcmd"

    try:
        shutil.unpack_archive(steamcmd_zip, steamcmd_dir)
    except:
        err("SteamCMD installation FAIL.")

    mixer.music.play()

    try:
        subprocess.run(
            [
                fr"{steamcmd_dir}\steamcmd.exe",
                "+force_install_dir",
                css_server_dir,
                "+login",
                "anonymous",
                "+app_update",
                "232330",
                "validate",
                "+quit"
            ]
        )
    except:
        err("CSS download FAIL.")

    print("\nCSS Assets download SUCCESS!")


def mount_assets(gmod_dir, assets_dir):
    print("\nMounting assets…")

    css_assets = [
        "cstrike_pak_000.vpk",
        "cstrike_pak_001.vpk",
        "cstrike_pak_002.vpk",
        "cstrike_pak_003.vpk",
        "cstrike_pak_004.vpk",
        "cstrike_pak_005.vpk",
        "cstrike_pak_006.vpk",
        "cstrike_pak_007.vpk",
        "cstrike_pak_008.vpk",
        "cstrike_pak_009.vpk",
        "cstrike_pak_010.vpk",
        "cstrike_pak_011.vpk",
        "cstrike_pak_012.vpk",
        "cstrike_pak_dir.vpk",
        "cstrike_pak.vpk.sound.cache",
        "maps"
    ]

    mkdir(assets_dir)

    Path(fr"{css_server_dir}\cstrike\maps\test_hardware.bsp").unlink()
    Path(fr"{css_server_dir}\cstrike\maps\test_speakers.bsp").unlink()

    for asset in css_assets:
        shutil.move(
            fr"{css_server_dir}\cstrike\{asset}",
            fr"{assets_dir}\{asset}"
        )

    rmdir(temp_dir)

    try:
        with open(fr"{gmod_dir}\cfg\mount.cfg", "r+") as f:
            lines = f.readlines()
            for i, line in enumerate(lines):
                if "cstrike" in line:
                    lines[i] = f"\t\"cstrike\"\t\"{assets_dir}\"\n"
                    break

            f.seek(0)
            f.writelines(lines)
    except FileNotFoundError:
        err(
            textwrap.dedent("""\
                CSS Assets mount FAIL.
                mount.cfg NOT detected.
                You should validate GMod."""
            )
        )

    print("Mount SUCCESS!")


def main():
    mixer.init()
    mixer.music.set_volume(0.69)
    load_sound("silence.mp3")

    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\\WOW6432Node\\Valve\\Steam"
        ) as steam_reg_key:
            steam_dir = winreg.QueryValueEx(steam_reg_key, "InstallPath")[0]
    except FileNotFoundError:
        err("Steam NOT detected.")

    steam_libs = None
    try:
        with open(fr"{steam_dir}\steamapps\libraryfolders.vdf") as f:
            steam_libs = vdf.load(f)["libraryfolders"]
    except:
        err("You should reinstall Steam.")

    gmod_dir = None
    for i in steam_libs:
        lib = steam_libs[i]
        if "4000" in lib["apps"]:
            gmod_dir = fr"{lib['path']}\steamapps\common\GarrysMod\garrysmod"
            break

    if gmod_dir is None or not Path(gmod_dir).is_dir():
        err("GMod NOT detected.")

    assets_dir = fr"{gmod_dir}\addons\CSS Assets"
    download_assets()
    mount_assets(gmod_dir, assets_dir)
    success()


if __name__=="__main__":
    main()
