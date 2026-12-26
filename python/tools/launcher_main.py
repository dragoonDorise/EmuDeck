import os
import sys
from pathlib import Path

if sys.platform == "darwin":
    os.environ["EMUDECK_HYBRID"] = "1"

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from functions.env import generate_python_env
generate_python_env()
from core.all import *

if system in ("darwin", "linux"):
    emu = Path(sys.argv[1]).stem  # strip off the .sh
else:
    emu = sys.argv[1]

emu_aliases = {
    "rosaliesmupengui": "rmg",
    "steamrommanager": "srm",
}
emulator_check_and_install(emu_aliases.get(emu.lower(), emu))

args = sys.argv[2:]
raw = sys.argv[2:]

# Detect if a button is held down at launch
y_pressed = False

sdl_vars = ("SDL_VIDEODRIVER", "SDL_AUDIODRIVER")
previous_sdl = {name: os.environ.get(name) for name in sdl_vars}
pygame = None

try:
    import pygame
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    pygame.joystick.init()
    print(f"[DEBUG] Gamepads detectados: {pygame.joystick.get_count()}")
    if pygame.joystick.get_count() > 0:
        js = pygame.joystick.Joystick(0)
        js.init()
        deadline = time.time() + 0.3
        while time.time() < deadline:
            pygame.event.pump()
            for e in pygame.event.get():
                if e.type == pygame.JOYBUTTONDOWN and e.button == 3:
                    y_pressed = True
                    print("Button detected")
            if y_pressed:
                break
    
except Exception as e:
    print(f"Button detection skipped: {e}")
    
finally:
    if pygame is not None:
        pygame.quit()

    for name, value in previous_sdl.items():
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value

# Per-emulator configuration menu (shown on Y button press)
if y_pressed:
    print(f"Y pressed - emu: '{emu.lower()}'")
    try:
        def ra_toggle_bezels():
            if settings.bezels:
                set_setting("bezels", False)
                retroarch_bezel_off_all()
            else:
                set_setting("bezels", True)
                retroarch_bezel_on_all()

        def ra_toggle_autosave():
            if settings.autosave:
                set_setting("autosave", False)
                retroarch_auto_save_off()
            else:
                set_setting("autosave", True)
                retroarch_auto_save_on()

        def ra_toggle_shaders_crt():
            if settings.shaders.classic:
                set_setting("shaders.classic", False)
                retroarch_crt_shader_off_all()
            else:
                set_setting("shaders.classic", True)
                retroarch_crt_shader_on_all()

        def ra_toggle_shaders_matrix():
            if settings.shaders.handhelds:
                set_setting("shaders.handhelds", False)
                retroarch_matrix_shaders_off_all()
            else:
                set_setting("shaders.handhelds", True)
                retroarch_matrix_shaders_on_all()

        bezels_status = "OFF" if settings.bezels else "ON"
        autosave_status = "OFF" if settings.autosave else "ON"
        crt_status = "OFF" if settings.shaders.classic else "ON"
        matrix_status = "OFF" if settings.shaders.handhelds else "ON"

        emu_menus = {
            "retroarch":    [
                  (f"Bezels: Turn {bezels_status}", ra_toggle_bezels),
                  (f"AutoSave: Turn {autosave_status}", ra_toggle_autosave),
                  (f"CRT Shaders: Turn {crt_status}", ra_toggle_shaders_crt),
                  (f"LCD Shaders: Turn {matrix_status}", ra_toggle_shaders_matrix),
                  ("Reset RetroArch configuration", retroarch_init),
            ],
            "dolphin-emu":  [("Reset Dolphin configuration", dolphin_init)],
            "duckstation":  [("Reset DuckStation configuration", duckstation_init)],
            "pcsx2-qt":     [("Reset PCSX2 configuration", pcsx2_init)],
            "ppsspp":       [("Reset PPSSPP configuration", ppsspp_init)],
            "rpcs3":        [("Reset RPCS3 configuration", rpcs3_init)],
            "cemu":         [("Reset Cemu configuration", cemu_init)],
            "ryujinx":      [("Reset Ryujinx configuration", ryujinx_init)],
            "vita3k":       [("Reset Vita3K configuration", vita3k_init)],
            "xemu-emu":     [("Reset Xemu configuration", xemu_init)],
            "mgba":         [("Reset mGBA configuration", mgba_init)],
            "melonds":      [("Reset melonDS configuration", melonds_init)],
            "mame":         [("Reset MAME configuration", mame_init)],
            "flycast":      [("Reset Flycast configuration", flycast_init)],
            "shadps4":      [("Reset ShadPS4 configuration", shadps4_init)],
            "citron":       [("Reset Citron configuration", citron_init)],
            "azahar":       [("Reset Azahar configuration", azahar_init)],
            "scummvm":      [("Reset ScummVM configuration", scummvm_init)],
            "primehack":    [("Reset PrimeHack configuration", primehack_init)],
            "bigpemu":      [("Reset BigPEmu configuration", bigpemu_init)],
            "supermodel":   [("Reset Supermodel configuration", supermodel_init)],
            "xenia":        [("Reset Xenia configuration", xenia_init)],
            "eden":         [("Reset Eden configuration", eden_init)],
        }
        print(f"Menu keys: {list(emu_menus.keys())}")
        menu_options = emu_menus.get(emu.lower(), [])
        print(f"Menu options for '{emu.lower()}': {menu_options}")
        if menu_options:
            popup_show_menu(f"Quick Menu", menu_options)
        else:
            print(f"No menu options found for emu '{emu.lower()}'")
    except Exception as e:
        print(f"Menu error: {e}")
        import traceback
        traceback.print_exc()

if system == "darwin":
    if emu.lower() == "es-de":
        exe = f"{emus_folder}/ES-DE.app"
    if emu.lower() == "steamrommanager":
        exe = f"{emus_folder}/Steam Rom Manager.app"
    if emu.lower() == "armsx2":
        exe = f"{emus_folder}/ARMSX2.app"
    if emu.lower() == "azahar":
        exe = f"{emus_folder}/Azahar.app"
    if emu.lower() == "bigpemu":
        exe = f"{emus_folder}/bigpemu.app"
    if emu.lower() == "cemu":
        exe = f"{emus_folder}/Cemu.app"
    if emu.lower() == "citron":
        exe = f"{emus_folder}/citron.app"
    if emu.lower() == "dolphin-emu":
        exe = f"{emus_folder}/Dolphin.app"
    if emu.lower() == "duckstation":
        exe = f"{emus_folder}/DuckStation.app"
    if emu.lower() == "flycast":
        exe = f"{emus_folder}/Flycast.app"
    if emu.lower() == "mame":
        exe = f"{emus_folder}/mame.app"
    if emu.lower() == "melonds":
        exe = f"{emus_folder}/melonds.app"
    if emu.lower() == "mgba":
        exe = f"{emus_folder}/mGBA.app"
    if emu.lower() == "model-2-emulator":
        exe = f"{emus_folder}/model-2-emulator.app"
    if emu.lower() == "pcsx2-qt":
        exe = f"{emus_folder}/PCSX2.app"
    if emu.lower() == "ppsspp":
        exe = f"{emus_folder}/PPSSPP.app"
    if emu.lower() == "primehack":
        exe = f"{emus_folder}/primehack.app"
    if emu.lower() == "retroarch":
        exe = f"{emus_folder}/RetroArch.app"
    if emu.lower() == "rosaliesmupengui":
        exe = f"{emus_folder}/rosaliesmupengui.app"
    if emu.lower() == "rpcs3":
        exe = f"{emus_folder}/rpcs3.app"
    if emu.lower() == "ryujinx":
        exe = f"{emus_folder}/ryujinx.app"
    if emu.lower() == "scummvm":
        exe = f"{emus_folder}/scummvm.app"
    if emu.lower() == "shadps4":
        exe = f"{emus_folder}/shadps4.app"
    if emu.lower() == "supermodel":
        exe = f"{emus_folder}/supermodel.app"
    if emu.lower() == "vita3k":
        exe = f"{emus_folder}/vita3k.app"
    if emu.lower() == "xemu-emu":
        exe = f"{emus_folder}/xemu.app"
    if emu.lower() == "xenia":
        exe = f"{emus_folder}/xenia.app"
    if emu.lower() == "yuzu":
        exe = f"{emus_folder}/yuzu.app"
    #Legacy names



if system == "linux":
    if emu.lower() == "es-de":
        exe = f"{emus_folder}/ES-DE.AppImage"
    if emu.lower() == "steamrommanager":
        exe = f"{emus_folder}/srm.AppImage"
    if emu.lower() == "azahar":
        exe = f"{emus_folder}/azahar.AppImage"
    if emu.lower() == "bigpemu":
        exe = f"{emus_folder}/BigPEmu/bigpemu"
    if emu.lower() == "cemu":
        exe = f"{emus_folder}/Cemu.AppImage"
    if emu.lower() == "citron":
        exe = f"{emus_folder}/citron.AppImage"
    if emu.lower() == "dolphin-emu":
        exe = "/usr/bin/flatpak run org.DolphinEmu.dolphin-emu"
    if emu.lower() == "duckstation":
        exe = "/usr/bin/flatpak run org.duckstation.DuckStation"
    if emu.lower() == "flycast":
        exe = "/usr/bin/flatpak run org.flycast.Flycast"
    if emu.lower() == "mame":
        exe = "/usr/bin/flatpak run org.mamedev.MAME"
    if emu.lower() == "melonds":
        exe = "/usr/bin/flatpak run net.kuribo64.melonDS"
    if emu.lower() == "mgba":
        exe = f"{emus_folder}/mGBA.AppImage"
    # if emu.lower() == "model-2-emulator":
    #     exe = f"{emus_folder}/model-2-emulator.AppImage"
    if emu.lower() == "pcsx2-qt":
        exe = f"{emus_folder}/pcsx2-Qt.AppImage"
    if emu.lower() == "ppsspp":
        exe = "/usr/bin/flatpak run org.ppsspp.PPSSPP"
    if emu.lower() == "primehack":
        exe = "/usr/bin/flatpak run io.github.shiiion.primehack"
    if emu.lower() == "retroarch":
        exe = "/usr/bin/flatpak run org.libretro.RetroArch"
    if emu.lower() == "rosaliesmupengui":
        exe = "/usr/bin/flatpak run com.github.Rosalie241.RMG"
    if emu.lower() == "rpcs3":
        exe = f"{emus_folder}/rpcs3.AppImage"
    if emu.lower() == "ryujinx":
        exe = f"{emus_folder}/ryujinx.AppImage"
    if emu.lower() == "scummvm":
        exe = "/usr/bin/flatpak run org.scummvm.ScummVM"
    if emu.lower() == "shadps4":
        exe = f"{emus_folder}/Shadps4-qt.AppImage"
    if emu.lower() == "supermodel":
        exe = "/usr/bin/flatpak run com.supermodel3.Supermodel"
    if emu.lower() == "vita3k":
        exe = f"{emus_folder}/Vita3K/Vita3K"
    if emu.lower() == "xemu-emu":
        exe = "/usr/bin/flatpak run app.xemu.xemu"
    if emu.lower() == "xenia":
        exe = f"{roms_path}/xbox360/xenia_canary.exe"
    if emu.lower() == "xenia-emu":
        exe = f"{emus_folder}/Xenia.AppImage"
    if emu.lower() == "armsx2":
        exe = f"{emus_folder}/armsx2.AppImage"
    if emu.lower() == "yuzu":
        exe = f"{emus_folder}/yuzu.AppImage"
    if emu.lower() == "eden":
          exe = f"{emus_folder}/Eden.AppImage"

if system.startswith("win"):
    if emu.lower() in ("es-de", "emulationstationde"):
        exe = str(esde_folder / "ES-DE.exe")
    if emu.lower() == "steamrommanager":
        exe = str(Path(os.environ["APPDATA"]) / "EmuDeck" / "SteamRomManager" / "srm.exe")
    if emu.lower() == "azahar":
        exe = f"{emus_folder}/azahar/azahar.exe"
    if emu.lower() == "bigpemu":
        exe = f"{emus_folder}/bigpemu/bigpemu.exe"
    if emu.lower() == "Cemu":
        exe = f"{emus_folder}/cemu/cemu.exe"
    if emu.lower() == "citron":
        exe = f"{emus_folder}/citron/citron.exe"
    if emu.lower() == "dolphin-emu" or emu.lower() == "dolphin":
        exe = f"{emus_folder}/Dolphin-x64/Dolphin.exe"
    if emu.lower() == "duckstation":
        exe = f"{emus_folder}/duckstation/duckstation-qt-x64-ReleaseLTCG.exe"
    if emu.lower() == "flycast":
        exe = f"{emus_folder}/flycast/flycast.exe"
    if emu.lower() == "mame":
        exe = f"{emus_folder}/mame/mame.exe"
    if emu.lower() == "melonds":
        exe = f"{emus_folder}/melonds/melonds.exe"
    if emu.lower() == "mgba":
        exe = f"{emus_folder}/mgba/mgba.exe"
    if emu.lower() == "model-2-emulator":
        exe = f"{emus_folder}/m2emulator/EMULATOR.EXE"
    if emu.lower() == "pcsx2-qt" or emu.lower() == "pcsx2":
        exe = f"{emus_folder}/pcsx2/pcsx2.exe"
    if emu.lower() == "ppsspp":
        exe = f"{emus_folder}/ppsspp/PPSSPPWindows64.exe"
    if emu.lower() == "primehack":
        exe = f"{emus_folder}/primehack/Dolphin.exe"
    if emu.lower() == "retroarch":
        exe = f"{emus_folder}/retroarch/retroarch.exe"
    if emu.lower() == "rpcs3":
        exe = f"{emus_folder}/rpcs3/rpcs3.exe"
    if emu.lower() == "ryujinx":
        exe = f"{emus_folder}/ryujinx/ryujinx.exe"
    if emu.lower() == "scummvm":
        exe = f"{emus_folder}/scummvm/scummvm.exe"
    if emu.lower() == "shadps4":
        exe = f"{emus_folder}/ShadPS4-qt/shadPS4QtLauncher.exe"
    if emu.lower() == "supermodel":
        exe = f"{emus_folder}/supermodel/supermodel.exe"
    if emu.lower() == "vita3k":
        exe = f"{emus_folder}/vita3k/vita3k.exe"
    if emu.lower() == "xemu-emu" or emu.lower() == "xemu":
        exe = f"{emus_folder}/xemu/xemu.exe"
    if emu.lower() == "xenia":
        exe = f"{emus_folder}/xenia/xenia_canary.exe"
    if emu.lower() == "yuzu":
        exe = f"{emus_folder}/yuzu/yuzu.exe"
    if emu.lower() == "eden":
        exe = f"{emus_folder}/eden-windows-msvc/eden.exe"

#netplay
if emu.lower() == "retroarch":
   if getattr(settings, "netplay", False) == True:
      set_setting("netplay_cmd","-H")
      netplay_set_ip()
   else:
      set_setting("netplay_cmd",'')


# SRM: regenerate userConfigurations.json if missing or incomplete
if emu.lower() == "steamrommanager":
    srm_wait_steam_users()
    srm_set_steam_account()
    srm_config = Path(srm_path) / "userData" / "userConfigurations.json"
    regenerate = False
    if not srm_config.exists():
        regenerate = True
    else:
        try:
            with open(srm_config, encoding="utf-8") as f:
                data = json.loads(f.read())
            if not isinstance(data, list) or not data:
                regenerate = True
        except Exception:
            regenerate = True
    if regenerate:
        print("SRM userConfigurations.json missing or incomplete, regenerating...")
        srm_init()

exe = str(exe)

#Launch popups
if emu.lower() == "retroarch":
   show_hotkeys("RetroArch", [                                                                                                               
         ("SELECT + START", "Exit emulation"),
         ("SELECT + L1", "Load save state"),
         ("SELECT + R1", "Save save state"),
         ("SELECT + L2", "Rewind"),
         ("SELECT + R2", "Fast Forward"),
   ])
   
if emu.lower() == "dolphin":
   show_hotkeys("Dolphin", [                                                                                                               
      ("SELECT + START", "Exit emulation"),
      ("SELECT + L1", "Load save state"),
      ("SELECT + R1", "Save save state"),
   ])
   
if emu.lower() == "dolphin" and any("wii" in a.lower() for a in sys.argv[1:]):
   controllers = get_connected_controllers()
   if controllers > 1:
       players = popup_wii_players("Wii Setup")
   else:
       players = 1
   
   if players:
       for p in range(1, players + 1):
           ctrl = popup_wii_controller_type("Wii Setup", player=p)
           print(f"Player {p}: {ctrl}")
           if ctrl is None:
               break
               
   
   

#Dobule "'XXX'" cleanup
if args:
    last = args[-1]
    if len(last) >= 2 and last.startswith("'") and last.endswith("'"):
        args[-1] = last[1:-1]


netplay_args = shlex.split(getattr(settings, "netplay_cmd", "") or "")
cmd = [exe] + netplay_args + args


if system.startswith("win"):
    cmd = [str(exe)] + netplay_args + args
    cmd = [part.replace("/", "\\") for part in cmd]
if system == "darwin":
    darwin_trust_app(exe)
    cmd = ["open", "-W", "-a", exe]
    if netplay_args or args:
        cmd += ["--args"] + netplay_args + args

cloudsync_remote = None
cloudsync_monitor = None
cloud_sync_on = bool(cloud_sync_provider) and str(cloud_sync_status).lower() == "true"
if cloud_sync_on and getattr(settings, "netplay", False) == False:
    cloudsync_remote = load_remote_cloud_sync()

    if cloudsync_remote:
        cloud_emu = {"dolphin-emu": "dolphin", "pcsx2-qt": "pcsx2", "armsx2": "pcsx2", "xemu-emu": "xemu", "model-2-emulator": "model2", "es-de": "all"}.get(emu.lower(), emu.lower())
        if cloud_emu != "all":
            cloud_emu = next((p.name for p in Path(saves_path).iterdir() if p.is_dir() and p.name.lower() == cloud_emu), None)
        try:
            if cloud_emu:
                cloudsync_remote.cloud_sync_download_emu(cloud_emu)
        except Exception as e:
            print(f"Error en cloud_sync_download_emu: {e}")

        cloudsync_monitor = threading.Thread(
            target=cloudsync_remote.monitor_and_upload,
            kwargs={"poll_interval": 1.0},
            daemon=True
        )
        cloudsync_monitor.start()
        
if system == "linux" and emu.lower() == "xenia":
    launcher_path = (Path(tools_path) / "launchers" / "xenia.sh").resolve()
    config_file = Path(f"{launcher_path}.config")
    proton_launcher = Path(emudeck_backend) / "tools" / "proton-launch.sh"
    app_id_script = Path(emudeck_backend) / "tools" / "appID.py"

    proton_version = os.environ.get("FORCED_PROTON_VER", "")

    if not proton_version and config_file.is_file():
        for line in config_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("FORCED_PROTON_VER="):
                proton_version = line.split("=", 1)[1].strip().strip("\"'")
                break

    proton_version = proton_version or "- Experimental"

    launcher_identity = f'"/usr/bin/bash" "{launcher_path}"'
    app_id = subprocess.check_output(
        [sys.executable, str(app_id_script), launcher_identity, "Xenia"],
        text=True,
    ).strip()

    subprocess.run(
        [
            "/usr/bin/bash",
            str(proton_launcher),
            "-p",
            proton_version,
            "-i",
            app_id,
            "--",
            str(exe),
            *args,
        ]
    )

    if cloud_sync_on:
        cloud_sync_upload_emu_all()

    shutil.rmtree(Path(saves_path) / ".gaming", ignore_errors=True)
    (Path(saves_path) / ".watching").unlink(missing_ok=True)
    sys.exit()

if system.startswith("win") and raw and raw[0] == "-L" and len(raw) > 2:
    args = [ raw[0], raw[1], " ".join(raw[2:]) ]
    cmd = [str(exe)] + netplay_cmd + args
    shell_status = True
elif system == "darwin":
    shell_status = False
else:
    cmd = shlex.join(cmd)
#    popup_show_info("title",cmd)
    cmd = cmd.replace("'/usr", "/usr")
    cmd = cmd.replace("' ", " ")
    cmd = cmd.replace("'", '"')
    #Last " for solo emulators
    if cmd.count('"') == 1:
       cmd = cmd.replace('"', "")

    shell_status = True

#Lossless scaling
if system == "linux":
   lsfg = Path(os.path.expanduser("~/lsfg"))
   lsfg_conf = Path(f"{tools_path}/lsfg/{emu.lower()}.toml")
   if lsfg.exists() and lsfg_conf.exists():
      os.environ["LSFGVK_CONFIG"] = str(lsfg_conf)
      cmd = f"{lsfg} {cmd}"


automap_keys = {"ryujinx": "yuzu", "eden": "yuzu", "dolphin-emu": "dolphin", "cemu": "cemu", "cemu-native": "cemu"}
automap_key = automap_keys.get(emu.lower())
if not raw and automap_key and automap_enabled(automap_key):
    popup_show_info("EmuDeck", "ATTENTION: AutoMap is enabled.\nYou won't be able to change controller settings in this emulator, other settings are not locked.\nIf you want to customize your controller settings please turn AutoMap off in the EmuDeck app")

emulator_launch_fixes(emu)

subprocess.run(cmd, check=True, shell=shell_status, creationflags=subprocess.CREATE_NO_WINDOW if system.startswith("win") else 0)

watch_file = Path(saves_path) / ".watching"
if watch_file.exists():
   watch_file.unlink()

if cloudsync_monitor:
   try:
      cloudsync_remote.cloud_sync_stop_monitor(cloudsync_monitor)
   except Exception as e:
      print(f"Error en cloud_sync_stop_monitor: {e}")
