#!/usr/bin/env bash
# Native Wayland breaks EmuDeck's frameless window with fractional scaling, run it through XWayland
args=()
if [ "$XDG_SESSION_TYPE" = "wayland" ] || [ -n "$WAYLAND_DISPLAY" ]; then
	args+=(--ozone-platform=x11)
fi
CPU_ARCH="x86"
if [ "$(uname -m)" = "aarch64" ] || [ "$(uname -m)" = "arm64" ]; then
	CPU_ARCH="arm"
fi
if [ -r /etc/os-release ] && grep -Eq '^ID="?armada"?$' /etc/os-release; then
	linuxID="ArmadaOS"
elif [ -e /usr/lib/armada/version ]; then
	linuxID="ArmadaOS"
elif [ "$(cat /etc/hostname)" = "playnix" ]; then
	linuxID="PlaynixOS"
else
	if command -v lsb_release >/dev/null 2>&1; then
		linuxID=$(lsb_release -si)
	elif [ -r /etc/os-release ]; then
		linuxID=$(. /etc/os-release && printf '%s' "${NAME%% *}")
	else
		linuxID="Unknown"
	fi
fi
if [ "$CPU_ARCH" == "arm" ] && [ "$linuxID" == "SteamOS" ]; then
	exec "$HOME/Applications/EmuDeck.AppImage" --appimage-extract-and-run "${args[@]}" "$@"
else
	exec "$HOME/Applications/EmuDeck.AppImage" "${args[@]}" "$@"
fi