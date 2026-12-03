#!/usr/bin/env bash

# Variables
KYTYPS5_emuName="KytyPS5"
KYTYPS5_emuFileName="kyty_launcher"
KYTYPS5_emuPath="$emusFolder/kytyps5"
KYTYPS5_dir="$KYTYPS5_emuPath"
KYTYPS5_configFile="$KYTYPS5_dir/Kyty.ini"

KYTYPS5_install(){
    echo "Begin KytyPS5 Install"
    local showProgress=$1

    local api_url='https://api.github.com/repos/KytyPS5/KytyPS5/releases/latest'
    local kytyps5_url
    kytyps5_url="$(curl -s -H "User-Agent: EmuDeck" "$api_url" \
        | jq -r '.assets[]
                 | select(.name | endswith("-Linux-x86_64.tar.gz"))
                 | .browser_download_url' \
        | head -n 1)"

    if [[ -z "$kytyps5_url" || "$kytyps5_url" == "null" ]]; then
        echo "Error getting latest KytyPS5 Linux x86_64 release URL"
        return 1
    fi

    if installEmuBI "$KYTYPS5_emuName" "$kytyps5_url" "" "tar.gz" "$showProgress"; then
        mkdir -p "$KYTYPS5_emuPath" || return 1

        if ! tar -xzf "$emusFolder/${KYTYPS5_emuName}.tar.gz" -C "$KYTYPS5_emuPath"; then
            echo "Error extracting KytyPS5"
            return 1
        fi

        rm -f "$emusFolder/${KYTYPS5_emuName}.tar.gz"

        chmod +x \
            "$KYTYPS5_emuPath/kyty_launcher" \
            "$KYTYPS5_emuPath/kyty_emulator" \
            "$KYTYPS5_emuPath/kyty_updater" || return 1
    else
        return 1
    fi
}

KYTYPS5_init(){
    setMSG "KytyPS5 - Configuration"

    mkdir -p "$KYTYPS5_dir" || return 1
    cp -R "$emudeckBackend/configs/kytyps5/." "$KYTYPS5_dir/" || return 1

    mkdir -p "$romsPath/ps5" || return 1
    cp -R "$emudeckBackend/roms/ps5/." "$romsPath/ps5/" || return 1

    KYTYPS5_setEmulationFolder
    KYTYPS5_setupSaves
    KYTYPS5_flushEmulatorLauncher
}

KYTYPS5_update(){
    KYTYPS5_install "$1"
}

KYTYPS5_setEmulationFolder(){
    echo "Begin KytyPS5 Path Config"

    sed -i "s|/run/media/mmcblk0p1/Emulation|${emulationPath}|g" "$KYTYPS5_configFile"
}

KYTYPS5_setupSaves(){
    echo "Begin KytyPS5 save link"

    linkToSaveFolder kytyps5 saves "$KYTYPS5_dir/_SaveData"
}

KYTYPS5_IsInstalled(){
    if [ -x "$KYTYPS5_emuPath/kyty_launcher" ] && \
       [ -x "$KYTYPS5_emuPath/kyty_emulator" ]; then
        echo "true"
    else
        echo "false"
    fi
}

KYTYPS5_resetConfig(){
    KYTYPS5_init &>/dev/null && echo "true" || echo "false"
}

KYTYPS5_flushEmulatorLauncher(){
    flushEmulatorLaunchers "KytyPS5"
}

KYTYPS5_addToSteam(){
    setMSG "Adding KytyPS5 to Steam"

    add_to_steam "kytyps5" "KytyPS5" "$toolsPath/launchers/kytyps5.sh" "$KYTYPS5_emuPath" "$emudeckBackend/icons/ico/kytyps5.ico" "Emulation"
}

KYTYPS5_uninstall(){
    echo "Begin KytyPS5 uninstall"

    rm -rf "$KYTYPS5_emuPath"
}