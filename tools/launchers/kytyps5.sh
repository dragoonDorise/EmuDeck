#!/usr/bin/env bash

cd "$HOME/.config/EmuDeck/backend/"
git pull
. "$HOME/.config/EmuDeck/backend/functions/all.sh"

launcherInit
emulatorInit "kytyps5"

exe=()
launch_args=()

cd "$KYTYPS5_emuPath" || exit 1

if [[ $# -eq 0 ]]; then
    exe=("$KYTYPS5_emuPath/kyty_launcher")
else
    exe=("$KYTYPS5_emuPath/kyty_emulator")

    removedLegacySingleQuotes=$(printf '%s' "$1" | sed "s/^'//; s/'$//")
    launch_args=("--game" "$removedLegacySingleQuotes")
fi

if [[ ! -f "${exe[0]}" ]]; then
    echo "Executable for '$KYTYPS5_emuName' not found: ${exe[0]}"
    exit 1
fi

chmod +x "${exe[0]}"

echo "Launching: ${exe[*]} ${launch_args[*]}"
"${exe[@]}" "${launch_args[@]}"

cloud_sync_uploadForced
rm -rf "$savesPath/.gaming"