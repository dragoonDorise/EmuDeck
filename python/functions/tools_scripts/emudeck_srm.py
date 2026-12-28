from core.all import *

def srm_steam_installed():
    if system == "darwin":
        return Path("/Applications/Steam.app").exists() or (home / "Applications" / "Steam.app").exists()
    if system.startswith("win"):
        return bool(steam_install_path) and (Path(steam_install_path) / "steam.exe").exists()
    return True

def srm_install_steam():
    set_msg("Installing Steam")
    temp = Path(tempfile.mkdtemp())
    if system == "darwin":
        manifest = requests.get("https://client-update.steamstatic.com/steam_client_osx", timeout=30).text
        package = re.search(r'appdmg_osx\.zip[^"\s]*', manifest).group(0)
        url = f"https://client-update.steamstatic.com/{package}"
        archive_path = temp / "steam.zip"
    else:
        url = "https://cdn.akamai.steamstatic.com/client/installer/SteamSetup.exe"
        archive_path = temp / "SteamSetup.exe"
    response = requests.get(url, stream=True, timeout=30)
    response.raise_for_status()
    with open(archive_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    if system.startswith("win"):
        subprocess.run([str(archive_path), "/S"], check=True)
        return True
    zipfile.ZipFile(archive_path).extractall(temp)
    subprocess.run(["tar", "-xzf", str(temp / "SteamMacBootstrapper.tar.gz"), "-C", str(temp)], check=True)
    for junk in (temp / "Steam.app").rglob("._*"):
        junk.unlink()
    try:
        shutil.copytree(temp / "Steam.app", "/Applications/Steam.app", symlinks=True)
    except PermissionError:
        (home / "Applications").mkdir(exist_ok=True)
        shutil.copytree(temp / "Steam.app", home / "Applications" / "Steam.app", symlinks=True)
    return True

def srm_wait_steam_users():
    def has_users():
        steam_dir = get_steam_paths()[0] if system.startswith("win") else steam_install_path
        userdata = Path(steam_dir) / "userdata"
        return userdata.is_dir() and any(d.is_dir() and d.name.isdigit() and d.name != "0" for d in userdata.iterdir())
    if has_users():
        return True
    if not srm_steam_installed():
        popup_show_progress("Steam", "Installing Steam, please wait...", srm_install_steam)
    try:
        if system == "darwin":
            steam_app = next(app for app in (Path("/Applications/Steam.app"), home / "Applications" / "Steam.app") if app.exists())
            subprocess.run(["open", str(steam_app)], check=True)
        elif system.startswith("win"):
            subprocess.Popen([get_steam_paths()[2]])
        else:
            subprocess.Popen(["steam"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"Unable to launch Steam: {e}")
    def wait():
        deadline = time.time() + 1800
        while not has_users() and time.time() < deadline:
            time.sleep(2)
    popup_show_progress("Steam", "We are opening Steam for you, please log in with your account. Steam ROM Manager will open as soon as you do.", wait)
    return has_users()

def srm_install():
    stat_install("srm")
    set_msg(f"Installing Steam Rom Manager")

    if not srm_steam_installed():
        try:
            srm_install_steam()
        except Exception as e:
            print(f"Error installing Steam: {e}")

    if system == "linux":
        type="AppImage"
        look_for=""
        destination = f"{emus_folder}"

    if system.startswith("win"):
        type = "exe"
        look_for = "portable"
        destination = Path(os.environ["APPDATA"]) / "EmuDeck" / "SteamRomManager"
        destination.mkdir(parents=True, exist_ok=True)

    if system == "darwin":
        type="dmg"
        look_for="arm64"
        destination = f"{emus_folder}"

    try:
        if system == "linux" and cpu_arch == "arm":
            repo=get_latest_release_gh("dragoonDorise/steam-rom-manager",type,"arm64.AppImage")
        else:
            repo=get_latest_release_gh("SteamGridDB/steam-rom-manager",type,look_for)

        install_emu("srm", repo, type, destination)
    except Exception as e:
        print(f"Error during install: {e}")
        return False


def srm_uninstall():
    if system == "linux":
        uninstall_emu("srm", "AppImage")
        shutil.rmtree(tools_path / "launchers" / "srm", ignore_errors=True)

        config_dir = Path(srm_path)
        if config_dir.exists():
            shutil.rmtree(config_dir, ignore_errors=True)
            print(f"Removed config directory at {config_dir}")

    if system.startswith("win"):
        appdata = Path(os.environ["APPDATA"])

        shutil.rmtree(appdata / "EmuDeck" / "SteamRomManager", ignore_errors=True)
        shutil.rmtree(tools_path / "launchers" / "srm", ignore_errors=True)
        (appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "EmuDeck" / "SteamRomManager.lnk").unlink(missing_ok=True)

        # Legacy installation
        shutil.rmtree(tools_path / "userData", ignore_errors=True)
        (tools_path / "srm.exe").unlink(missing_ok=True)

    if system == "darwin":
        uninstall_emu("Steam Rom Manager", "app")

    return True

def srm_is_installed():
    if system == "linux":
        return (emus_folder / "srm.AppImage").exists() or (Path(tools_path) / "Steam-ROM-Manager.AppImage").exists()
    if system.startswith("win"):
        return (Path(os.environ["APPDATA"]) / "EmuDeck" / "SteamRomManager" / "srm.exe").exists()
    if system == "darwin":
        return (emus_folder / "Steam Rom Manager.app").exists()
    return False

def srm_init():
    set_msg(f"Setting up Steam Rom Manager")
    if hybrid_mode and system.startswith("win"):
        user_data = Path(srm_path) / "userData"
        user_data.mkdir(parents=True, exist_ok=True)
        templates = Path(bash_backend) / "configs" / "steam-rom-manager" / "userData"
        set_msg("Steam Rom Manager - Configuration")
        shutil.copy(templates / "userSettings.json", user_data)

        set_msg("Steam Rom Manager - Creating Parsers & Steam Input profiles")
        srm_create_parsers_windows()
        shutil.copy(templates / "controllerTemplates.json", user_data)
        shutil.copy(templates / "controllerTemplates.json", Path(os.environ["APPDATA"]) / "steam-rom-manager" / "userData")
        shutil.copytree(Path(bash_backend) / "configs" / "steam-input", Path(steam_install_path) / "controller_base" / "templates", dirs_exist_ok=True)

        fixes = [("Users\\", "Users\\\\"), (":\\", ":\\\\"), ("\\\\\\", "\\\\")]
        for name, pairs in (("userSettings.json", [("C:\\\\Emulation", str(emulation_path)), ("EMUSPATH", str(emus_folder).replace("\\", "\\\\")), ("STEAMPATH", steam_install_path_srm)] + fixes),
                            ("controllerTemplates.json", [("STEAMPATH", steam_install_path_srm)] + fixes)):
            text = (user_data / name).read_text(encoding="utf-8-sig")
            for old, new in pairs:
                text = text.replace(old, new)
            lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
            if lines[-1] == "":
                lines.pop()
            (user_data / name).write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))

        login_users = Path(steam_install_path) / "config" / "loginusers.vdf"
        if login_users.is_file():
            accounts = []
            for _, block in re.findall(r'(?s)"(\d{17})"\s*\{(.*?)\}', login_users.read_text(encoding="utf-8", errors="replace")):
                name = re.search(r'"AccountName"\s*"([^"]*)"', block)
                if name and name.group(1):
                    accounts.append(name.group(1))
            data = json.loads((user_data / "userSettings.json").read_text(encoding="utf-8"))
            if len(accounts) == 1 and data.get("environmentVariables"):
                data["environmentVariables"]["userAccounts"] = accounts
                (user_data / "userSettings.json").write_text(json.dumps(data, indent=4), encoding="utf-8")
        return True
    if hybrid_mode and system == "linux":
        copy_and_set_settings_file("common/srm/userData/userSettings.json", f"{srm_path}/userData")
        srm_add_extra_parsers()
        srm_set_emulation_folder()
        srm_set_env()
    else:
        copy_setting_dir(f"common/srm/",f"{srm_path}")
        copy_and_set_settings_file(f"common/srm/userData/userSettings.json", f"{srm_path}/userData")
        copy_and_set_settings_file(f"common/srm/userData/userConfigurations.json", f"{srm_path}/userData")
        srm_frame_settings()
        srm_add_optional_parsers()
    if system == "linux":
        srm_add_controller_template()
        srm_add_steam_input_profiles()
        srm_flush_tool_launcher()
        add_steam_input_custom_icons()
        srm_flush_old_symlinks()
    if system.startswith("win"):
        srm_windows_paths()
    srm_set_steam_account()
    return True


def srm_set_steam_account():
    userdata = Path(steam_install_path) / "userdata"
    user_settings = Path(srm_path) / "userData" / "userSettings.json"
    if not userdata.is_dir() or not user_settings.is_file():
        return False
    accounts = [d for d in userdata.iterdir() if d.is_dir() and d.name.isdigit() and d.name != "0"]
    if not accounts:
        return False

    def last_used(account):
        localconfig = account / "config" / "localconfig.vdf"
        return max(account.stat().st_mtime, localconfig.stat().st_mtime if localconfig.is_file() else 0)

    account_id = max(accounts, key=last_used).name
    data = json.loads(user_settings.read_text(encoding="utf-8"))
    data.setdefault("environmentVariables", {})["userAccounts"] = [account_id]
    user_settings.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"SRM Steam account: {account_id}")
    return True


def srm_set_emulation_folder():
    user_data = Path(srm_path) / "userData"
    replacements = {
        "userConfigurations.json": [("/run/media/mmcblk0p1/Emulation/tools", tools_path),
                                    ("/run/media/mmcblk0p1/Emulation/storage", storage_path),
                                    ("/home/deck", home)],
        "userSettings.json": [("/home/deck", home),
                              ("/run/media/mmcblk0p1/Emulation/roms", roms_path),
                              ("/run/media/mmcblk0p1/Emulation/tools", tools_path)],
    }
    for name, pairs in replacements.items():
        file = user_data / name
        if file.is_file():
            for old, new in pairs:
                sed(old, str(new), file)
    return True


def srm_set_env():
    set_msg("Steam Rom Manager - Set enviroment")
    user_settings = Path(srm_path) / "userData" / "userSettings.json"
    if not user_settings.is_file():
        return False
    data = json.loads(user_settings.read_text(encoding="utf-8"))
    environment = data.setdefault("environmentVariables", {})
    environment["steamDirectory"] = str(home / ".steam" / "steam")
    environment["romsDirectory"] = str(roms_path)
    user_settings.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    srm_frame_settings()
    return True


def srm_steam_path() -> Optional[Path]:
    for candidate in (home / ".local" / "share" / "Steam", home / ".steam" / "steam"):
        if candidate.is_dir():
            return candidate
    return None


def srm_add_controller_template():
    source = Path(emudeck_backend) / "configs" / "common" / "srm" / "userData" / "controllerTemplates.json"
    destination = copy_with_backup(source, Path(srm_path) / "userData" / "controllerTemplates.json")
    steam = srm_steam_path()
    if steam is None:
        print("Steam install not found")
        return False
    sed("/home/deck/.local/share/Steam", str(steam), destination)
    return True


def srm_add_steam_input_profiles():
    set_msg("Steam Rom Manager - Adding Steam input profiles")
    templates = home / ".steam" / "steam" / "controller_base" / "templates"
    for old in ("ares", "cemu", "citra", "duckstation", "emulationstation-de", "melonds", "mGBA", "pcsx2", "ppsspp", "rmg"):
        (templates / f"{old}_controller_config.vdf").unlink(missing_ok=True)
    return add_steam_input_templates()


def srm_flush_tool_launcher():
    source = get_launchers_source_dir() / "srm" / "steamrommanager.sh"
    destination = Path(tools_path) / "launchers" / "srm" / "steamrommanager.sh"
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    destination.chmod(destination.stat().st_mode | 0o111)
    return True


def srm_flush_old_symlinks():
    for name in ("mame2003", "mamecurrent"):
        link = Path(roms_path) / name
        if link.is_symlink():
            link.unlink()
    return True


def srm_add_extra_parsers():
    if hybrid_mode and system == "linux":
        copy_with_backup(Path(bash_backend) / "configs" / "steam-rom-manager" / "userData" / "userConfigurations.json",
                         Path(srm_path) / "userData" / "userConfigurations.json")
        extra_parsers = [
            (bigpemu_is_installed(), ["atari_jaguar_bigpemu.json"]),
            ((emus_folder / "zsnes" / "SUPERZSNES").is_file(), ["nintendo_snes-zsnes.json"]),
            (flycast_is_installed(), ["sega_dreamcast_flycast.json", "atomiswave_flycast.json", "naomi_flycast.json", "naomi2_flycast.json"]),
            (azahar_is_installed(), ["nintendo_3ds_azahar.json"]),
            (mame_is_installed(), ["arcade_mame.json", "philips_cdi_mame.json", "snk_neogeocd_mame.json"]),
            (mgba_is_installed(), ["nintendo_gb_mgba.json", "nintendo_gba_mgba.json", "nintendo_gbc_mgba.json"]),
            (melonds_is_installed(), ["nintendo_nds_melonds.json"]),
            (rmg_is_installed(), ["nintendo_64_rmg.json"]),
            (citron_is_installed(), ["nintendo_switch_citron.json"]),
            (armsx2_is_installed(), ["sony_ps2_armsx2.json"]),
            (pcsx2_is_installed(), ["sony_ps2_pcsx2.json"]),
            (yuzu_is_installed(), ["nintendo_switch_yuzu.json"]),
        ]
        for installed, parsers in extra_parsers:
            if installed:
                for parser in parsers:
                    srm_add_parser(Path(parser))
    else:
        copy_and_set_settings_file("common/srm/userData/userConfigurations.json", f"{srm_path}/userData")
        srm_add_optional_parsers()
    srm_set_emulation_folder()
    return True


def srm_get_parser(parser_path: Path) -> dict:
    text = parser_path.read_text(encoding="utf-8")
    text = text.replace("/run/media/mmcblk0p1/Emulation/tools", str(tools_path))
    text = text.replace("/run/media/mmcblk0p1/Emulation/storage", str(storage_path))
    text = text.replace("/home/deck", str(home))
    text = text.replace("EMULATIONPATH", str(emulation_path))
    text = text.replace(".EXT", ".bat" if system.startswith("win") else ".sh")
    return json.loads(text)


def srm_parser_template(parser_path: Path) -> Path:
    if hybrid_mode and system == "linux":
        return Path(bash_backend) / "configs" / "steam-rom-manager" / "userData" / "parsers" / "optional" / Path(parser_path).name
    return Path(parser_path)


def srm_add_parser(parser_path: Path) -> bool:
    parser_path = srm_parser_template(parser_path)
    if not parser_path.is_file():
        return False
    new_cfg = srm_get_parser(parser_path)
    parser_id = new_cfg.get("parserId")
    print(f"Parser ID: {parser_id}")

    srm_user_configurations = Path(srm_path) / "userData" / "userConfigurations.json"
    srm_user_configurations.parent.mkdir(parents=True, exist_ok=True)
    if not srm_user_configurations.exists():
        srm_user_configurations.write_text("[]", encoding="utf-8")

    configs = json.loads(srm_user_configurations.read_text(encoding="utf-8"))

    if any(item.get("parserId") == parser_id for item in configs):
        return True

    print("adding parser")
    configs.append(new_cfg)

    srm_user_configurations.write_text(
        json.dumps(configs, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if system == "linux":
        srm_set_emulation_folder()
        srm_sort_parsers()
    return True


def srm_remove_parser(parser_path: Path) -> bool:
    parser_path = srm_parser_template(parser_path)
    srm_user_configurations = Path(srm_path) / "userData" / "userConfigurations.json"
    if not parser_path.is_file() or not srm_user_configurations.exists():
        return False
    parser_id = srm_get_parser(parser_path).get("parserId")

    configs = json.loads(srm_user_configurations.read_text(encoding="utf-8"))
    remaining = [item for item in configs if item.get("parserId") != parser_id]
    if len(remaining) == len(configs):
        print(f"Parser {parser_id} not found in SRM configuration")
        return True

    srm_user_configurations.write_text(
        json.dumps(remaining, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if system == "linux":
        srm_set_emulation_folder()
        srm_sort_parsers()
    return True


def srm_get_emulator_parsers(emu: str) -> list:
    parsers = []
    for os_dir in ("common", system):
        folder = Path(emudeck_backend) / "configs" / os_dir / "srm" / "userData" / "parsers" / "optional" / emu
        if folder.is_dir():
            parsers += sorted(folder.glob("*.json"))
    return parsers


def srm_add_emulator_parsers(emu: str) -> None:
    if hybrid_mode and system.startswith("win"):
        srm_create_parsers_windows()
        return
    if system != "linux" and not srm_is_installed():
        return
    for parser in srm_get_emulator_parsers(emu):
        srm_add_parser(parser)
    if system != "linux":
        srm_sort_parsers()


def srm_remove_emulator_parsers(emu: str) -> None:
    if hybrid_mode and system.startswith("win"):
        return
    for parser in srm_get_emulator_parsers(emu):
        srm_remove_parser(parser)


def srm_create_parsers_windows():
    templates = Path(bash_backend) / "configs" / "steam-rom-manager" / "userData" / "parsers" / "emudeck"
    parsers_folder = Path(srm_path) / "userData" / "parsers"
    appdata_parsers = Path(os.environ["APPDATA"]) / "steam-rom-manager" / "userData" / "parsers"
    for folder in (appdata_parsers, parsers_folder):
        shutil.rmtree(folder / "emudeck", ignore_errors=True)
        (folder / "emudeck").mkdir(parents=True, exist_ok=True)
        (folder / "custom").mkdir(parents=True, exist_ok=True)

    ps1 = getattr(settings, "sh", None)
    ps = lambda name: str(getattr(ps1, name, "")).lower()
    exclusions = ["nintendo_gbc-ra-sameboy.json", "nintendo_gb-ra-sameboy.json", "sega_saturn-ra-yabause.json", "sony_psx-ra-swanstation.json"]
    if ps("emuMULTI") == "ra":
        exclusions += ["ares/"]
    elif ps("emuMULTI") not in ("both", "undefined"):
        exclusions += ["atari_2600-ra-stella.json", "amiga_1200-ra-puae.json", "amiga_cd-ra-puae.json",
                       "bandai_wonderswan_color-ra-mednafen_swan.json", "bandai_wonderswan-ra-mednafen_swan.json",
                       "nec_pc_engine_turbografx_16_cd-ra-beetle_pce.json", "nec_pc_engine_turbografx_16-ra-beetle_pce.json",
                       "nintendo_64-ra-mupen64plus_next.json", "nintendo_gb-ra-gambatte.json", "nintendo_gb-ra-sameboy.json",
                       "nintendo_gba-ra-mgba.json", "nintendo_gbc-ra-gambatte.json", "nintendo_gbc-ra-sameboy.json",
                       "nintendo_nes-ra-mesen.json", "nintendo_snes-ra-bsnes_hd.json", "nintendo_snes-ra-snes9x.json",
                       "sega_32X-ra-picodrive.json", "sega_CD_Mega_CD-ra-genesis_plus_gx.json", "sega_dreamcast-ra-flycast.json",
                       "sega_game_gear-ra-genesis_plus_gx.json", "sega_genesis-ra-genesis_plus_gx_wide.json",
                       "sega_genesis-ra-genesis_plus_gx.json", "sega_mastersystem-ra-genesis-plus-gx.json",
                       "sinclair_zx-spectrum-ra-fuse.json", "snk_neo_geo_pocket_color-ra-beetle_neopop.json",
                       "snk_neo_geo_pocket-ra-beetle_neopop.json"]

    alternatives = [
        ("emuPSX", "duckstation", ["sony_psx-ra-swanstation.json", "sony_psx-ra-beetle_psx_hw.json"], ["sony_psx-duckstation.json"]),
        ("emuPSP", "ppsspp", ["sony_psp-ra-ppsspp.json"], ["sony_psp-ppsspp.json"]),
        ("emuNDS", "melonds", ["nintendo_ds-ra-melonds.json"], ["nintendo_ds-melonds.json"]),
        ("emuDreamcast", "flycast", ["sega_dreamcast-ra-flycast.json", "arcade_naomi-ra-flycast.json"],
         ["sega_dreamcast-flycast.json", "arcade_naomi-flycast.json"]),
        ("emuGBA", "mgba", ["nintendo_gameboy-advance-ares.json", "nintendo_gba-ra-mgba.json", "nintendo_gb-ra-gambatte.json", "nintendo_gbc-ra-gambatte.json"],
         ["nintendo_gba-mgba.json", "nintendo_gbc-mgba.json", "nintendo_gb-mgba.json"]),
    ]
    for var, standalone, if_standalone, otherwise in alternatives:
        if ps(var) != "both":
            exclusions += if_standalone if ps(var) == standalone else otherwise

    installed = [
        (["primehack"], ["nintendo_primehack.json"]),
        (["RPCS3"], ["sony_ps3-rpcs3-extracted_iso_psn.json", "sony_ps3-rpcs3-pkg.json"]),
        (["azahar/azahar.exe"], ["nintendo_3ds-azahar.json"]),
        (["Dolphin-x64/Dolphin.exe"], ["nintendo_gc-dolphin.json", "nintendo_wii-dolphin.json"]),
        (["duckstation/duckstation-qt-x64-ReleaseLTCG.exe"], ["sony_psx-duckstation.json"]),
        (["PPSSPP/PPSSPPWindows64.exe"], ["sony_psp-ppsspp.json"]),
        (["yuzu/yuzu-windows-msvc"], ["nintendo_switch-yuzu.json"]),
        (["cemu"], ["nintendo_wiiu-cemu-rpx.json", "nintendo_wiiu-cemu-wud-wux-wua.json"]),
        (["Ryujinx"], ["nintendo_switch-ryujinx.json"]),
        (["PCSX2-Qt/pcsx2-qtx64.exe"], ["sony_ps2-pcsx2.json"]),
        (["SuperModel"], ["sega_arcade-supermodel.json"]),
        (["ScummVM/scummvm.exe"], ["scumm_scummvm.json"]),
        (["vita3k/vita3k.exe"], ["sony_psvita-vita3k-pkg.json"]),
        (["mgba/mgba.exe"], ["nintendo_gba-mgba.json", "nintendo_gb-mgba.json", "nintendo_gbc-mgba.json"]),
        (["BigPEmu/BigPEmu.exe"], ["atari_jaguar-bigpemu.json"]),
        (["SuperModel"], ["sega_model_3-supermodel.json"]),
        (["m2emulator"], ["sega_model2-model2emulator.json"]),
        (["zsnes/SUPERZSNES.exe"], ["nintendo_snes-zsnes.json"]),
        (["kytyps5/kyty_launcher.exe", "kytyps5/kyty_emulator.exe"], ["sony_ps5-kytyps5.json"]),
    ]
    for paths, parsers in installed:
        if not all((Path(emus_folder) / path).exists() for path in paths):
            exclusions += parsers

    logs = Path(emudeck_folder) / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / "SRM_exclusionList.log").write_bytes(("\r\n".join(exclusions) + "\r\n").encode("utf-8-sig"))

    excluded = {name.lower() for name in exclusions}
    if ps("steamAsFrontend") != "false":
        for template in templates.glob("*.json"):
            if template.name.lower() not in excluded:
                shutil.copy(template, appdata_parsers / "emudeck")
                shutil.copy(template, parsers_folder / "emudeck")
    else:
        for name in ("0_emulationstationde.json", "1_emulators.json"):
            shutil.copy(templates / name, parsers_folder / "emudeck")

    contents = []
    for root, dirs, files in os.walk(parsers_folder):
        dirs.sort(key=str.upper)
        contents += [(Path(root) / name).read_text(encoding="utf-8-sig") for name in sorted(files, key=str.upper) if name.lower().endswith(".json")]
    text = "[\n" + ",".join(contents) + "\n]"
    for old, new in (("C:\\\\Emulation", str(emulation_path)),
                     ("EMUSPATH", str(emus_folder).replace("\\", "\\\\")),
                     ("USERPATH", str(home)),
                     ("Users\\", "Users\\\\"),
                     (":\\", ":\\\\"),
                     ("\\\\\\", "\\\\"),
                     (r"${/.*[/\\\]([^/\\\]+)[/\\\]/|${filePath}}", r"${/.*[/\\\\]([^/\\\\]+)[/\\\\]/|${filePath}}")):
        text = text.replace(old, new)
    lines = text.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    (Path(srm_path) / "userData" / "userConfigurations.json").write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    return True


def srm_sort_parsers() -> None:
    srm_user_configurations = Path(srm_path) / "userData" / "userConfigurations.json"
    if not srm_user_configurations.is_file():
        return
    if system == "linux":
        configs = json.loads(srm_user_configurations.read_text(encoding="utf-8"))
        configs.sort(key=lambda cfg: (cfg.get("configTitle") is not None, cfg.get("configTitle") or ""))
        srm_user_configurations.write_text(json.dumps(configs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return
    srm_top_parsers = (
        "Emulators - Emulators",
        "Cloud Services - Cloud Services",
        "Generic Applications - Generic Applications",
        "Remote Play Clients - Remote Play Clients",
        "Desktop Applications",
    )

    def natural(text):
        return [int(part) if part.isdigit() else part.casefold() for part in re.split(r"(\d+)", text)]

    def sort_key(cfg):
        title = cfg.get("configTitle", "")
        if title in srm_top_parsers:
            return (0, srm_top_parsers.index(title), [], [])
        system_name, _, emulator = title.partition(" - ")
        return (1, 0, natural(system_name), natural(emulator))

    configs = json.loads(srm_user_configurations.read_text(encoding="utf-8"))
    srm_user_configurations.write_text(
        json.dumps(sorted(configs, key=sort_key), indent=2, ensure_ascii=False), encoding="utf-8"
    )


def srm_check_parsers():
    user_data = Path(srm_path) / "userData"
    try:
        settings_data = json.loads((user_data / "userSettings.json").read_text(encoding="utf-8"))
        steam_dir = settings_data.get("environmentVariables", {}).get("steamDirectory") or ""
    except (OSError, ValueError):
        steam_dir = ""
    if not steam_dir:
        print("Steam ROM Manager steamDirectory is empty, running srm_init...")
        srm_init()
    if hybrid_mode and system.startswith("win"):
        if steam_dir:
            srm_create_parsers_windows()
        return True
    try:
        parsers =json.loads((user_data / "userConfigurations.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        parsers = []
    if not parsers:
        print("Steam ROM Manager has no parsers, restoring configuration...")
        srm_add_extra_parsers()
        srm_set_emulation_folder()
    return True


def srm_delete_cache():
    steam = srm_steam_path()
    if steam is None:
        print("Steam install not found")
        return False
    for config in (steam / "userdata").glob("*/config"):
        if config.is_dir():
            shutil.rmtree(config, ignore_errors=True)
    print("Cache deleted successfully.")
    return True


def srm_frame_settings():
    if system != "linux" or get_product_name() != "frame":
        return
    user_settings = Path(srm_path) / "userData" / "userSettings.json"
    if not user_settings.is_file():
        return
    data = json.loads(user_settings.read_text(encoding="utf-8"))
    data["autoKillSteam"] = False
    data["autoRestartSteam"] = False
    user_settings.write_text(json.dumps(data, indent=2), encoding="utf-8")


def srm_windows_paths():
    sed(':\\',':\\\\',f"{srm_path}/userData/userConfigurations.json")
    sed('/','\\\\',f"{srm_path}/userData/userConfigurations.json")
    sed('${\\\\}','${/}',f"{srm_path}/userData/userConfigurations.json")


    sed('\\','\\\\',f"{srm_path}/userData/userSettings.json")
    sed('/','\\\\',f"{srm_path}/userData/userSettings.json")





def srm_install_init():
    srm_install()
    srm_init()

def srm_add_optional_parsers():
    folders = [Path(emudeck_backend) / "configs" / os_dir / "srm" / "userData" / "parsers" / "optional" for os_dir in ("common", system)]
    emulators = sorted({d.name for folder in folders if folder.is_dir() for d in folder.iterdir() if d.is_dir()})
    for emu in emulators:
        is_installed = globals().get(f"{emu}_is_installed")
        if emu == "steam" or (is_installed and is_installed()):
            for parser in srm_get_emulator_parsers(emu):
                srm_add_parser(parser)
    srm_sort_parsers()
