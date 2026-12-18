#!/usr/bin/env bash
# Install the system packages needed for SDR hardware work.
#
# Supports Arch (official repositories only, no AUR) and Debian/Ubuntu.
# Python packages are NOT installed here: those are managed by uv (`make init`).
#
#   ./deps.sh             install
#   ./deps.sh --dry-run   show what would be installed, change nothing
#   ./deps.sh --yes       don't prompt (pacman --noconfirm / apt-get -y)
#   ./deps.sh --no-images skip downloading the USRP FPGA/firmware images
#
# Packages that don't exist in the configured repositories are skipped with a
# warning rather than aborting the whole install.

set -euo pipefail

DRY_RUN=0
ASSUME_YES=0
FETCH_IMAGES=1

usage() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; }

for arg in "$@"; do
    case "$arg" in
        -n|--dry-run)  DRY_RUN=1 ;;
        -y|--yes)      ASSUME_YES=1 ;;
        --no-images)   FETCH_IMAGES=0 ;;
        -h|--help)     usage; exit 0 ;;
        *) echo "unknown option: $arg" >&2; usage >&2; exit 2 ;;
    esac
done

# --- package lists ----------------------------------------------------------
# Grouped by purpose; keep the two distros' lists in the same order.

ARCH_PKGS=(
    # USRP (UHD) driver, tools and Python bindings
    libuhd python-uhd
    # SoapySDR vendor-neutral layer + modules (USRP, Pluto/ANTSDR, RTL-SDR)
    soapysdr soapyuhd soapyplutosdr soapyrtlsdr
    # Analog Devices IIO: ANTSDR / Pluto in Pluto-firmware mode
    libiio
    # GNU Radio and the osmosdr source/sink blocks
    gnuradio gnuradio-companion gnuradio-osmosdr
    # GUI receivers and analysis
    gqrx inspectrum urh wireshark-qt
    # Other common SDR hardware and decoders
    rtl-sdr hackrf multimon-ng sox
)

DEBIAN_PKGS=(
    # USRP (UHD) driver, tools and Python bindings
    uhd-host libuhd-dev python3-uhd
    # SoapySDR vendor-neutral layer + modules (USRP, Pluto/ANTSDR, RTL-SDR)
    soapysdr-tools python3-soapysdr soapysdr-module-uhd soapysdr-module-plutosdr
    soapysdr-module-rtlsdr
    # Analog Devices IIO: ANTSDR / Pluto in Pluto-firmware mode
    libiio-utils libiio-dev python3-libiio
    # GNU Radio and the osmosdr source/sink blocks
    gnuradio gr-osmosdr
    # GUI receivers and analysis
    gqrx-sdr inspectrum wireshark
    # Other common SDR hardware and decoders
    rtl-sdr hackrf multimon-ng sox
    # Extra decoders Debian/Ubuntu package (not in Arch's official repos):
    # readsb = ADS-B reference decoder for RTL-SDR (lab 05), direwolf = APRS.
    # gr-gsm (lab 07) is not packaged: build it from source if you need it.
    readsb direwolf
)

# --- helpers ----------------------------------------------------------------

info() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33mwarning:\033[0m %s\n' "$*" >&2; }

SUDO=()
if [[ $EUID -ne 0 ]]; then
    command -v sudo >/dev/null || { echo "need root or sudo" >&2; exit 1; }
    SUDO=(sudo)
fi

run() {
    printf '  $ %s\n' "$*"
    if [[ $DRY_RUN -eq 0 ]]; then "$@"; fi
}

detect_distro() {
    [[ -r /etc/os-release ]] || { echo "cannot read /etc/os-release" >&2; exit 1; }
    # shellcheck disable=SC1091
    . /etc/os-release
    local ids=" ${ID:-} ${ID_LIKE:-} "
    if [[ $ids == *" arch "* ]]; then
        echo arch
    elif [[ $ids == *" debian "* || $ids == *" ubuntu "* ]]; then
        echo debian
    else
        echo "unsupported distribution: ${PRETTY_NAME:-${ID:-unknown}} (Arch or Debian/Ubuntu only)" >&2
        exit 1
    fi
}

# Split a package list into AVAILABLE / MISSING using a per-distro probe.
AVAILABLE=()
MISSING=()
partition() {
    local probe=$1; shift
    local p
    for p in "$@"; do
        if "$probe" "$p"; then AVAILABLE+=("$p"); else MISSING+=("$p"); fi
    done
}

arch_has()   { pacman -Si "$1" >/dev/null 2>&1; }
debian_has() { [[ -n "$(apt-cache policy "$1" 2>/dev/null | awk '/Candidate:/ {print $2}' | grep -v '(none)')" ]]; }

# --- install ----------------------------------------------------------------

install_arch() {
    partition arch_has "${ARCH_PKGS[@]}"
    report
    local flags=(-S --needed)
    [[ $ASSUME_YES -eq 1 ]] && flags+=(--noconfirm)
    info "Installing with pacman (official repos only)"
    if ! run "${SUDO[@]}" pacman "${flags[@]}" "${AVAILABLE[@]}"; then
        warn "pacman failed. If it was a 404 / out-of-date database, run 'sudo pacman -Syu' and retry."
        exit 1
    fi
}

install_debian() {
    if [[ $DRY_RUN -eq 0 ]]; then
        info "Refreshing apt package lists"
        run "${SUDO[@]}" apt-get update
    else
        info "Dry run: checking against the current apt cache (not refreshed)"
    fi
    partition debian_has "${DEBIAN_PKGS[@]}"
    report
    local flags=(install)
    [[ $ASSUME_YES -eq 1 ]] && flags+=(-y)
    info "Installing with apt-get"
    run "${SUDO[@]}" apt-get "${flags[@]}" "${AVAILABLE[@]}"
}

report() {
    info "${#AVAILABLE[@]} package(s) to install: ${AVAILABLE[*]}"
    if [[ ${#MISSING[@]} -gt 0 ]]; then
        warn "not in your repositories, skipped: ${MISSING[*]}"
    fi
    [[ ${#AVAILABLE[@]} -gt 0 ]] || { warn "nothing to install"; exit 1; }
}

fetch_uhd_images() {
    [[ $FETCH_IMAGES -eq 1 ]] || return 0
    local dl
    dl=$(command -v uhd_images_downloader 2>/dev/null \
        || ls /usr/lib/uhd/utils/uhd_images_downloader.py 2>/dev/null \
        || true)
    if [[ -z $dl ]]; then
        if [[ $DRY_RUN -eq 1 ]]; then dl=uhd_images_downloader; else
            warn "uhd_images_downloader not found; skipping USRP images"; return 0
        fi
    fi
    info "Downloading USRP FPGA/firmware images"
    run "${SUDO[@]}" "$dl"
}

post_install_notes() {
    cat <<'EOF'

Next steps
  * Re-plug USB radios so the new udev rules apply
    (or: sudo udevadm control --reload-rules && sudo udevadm trigger).
  * Wireshark without root: add yourself to the 'wireshark' group
    (sudo usermod -aG wireshark "$USER"), then log out and back in.
    On Debian, answer "yes" in: sudo dpkg-reconfigure wireshark-common
  * Rebuild the venv so it sees the new Python bindings:
        make init && make check-bindings && make probe
EOF
}

main() {
    local distro
    distro=$(detect_distro)
    info "Detected: $distro$([[ $DRY_RUN -eq 1 ]] && echo ' (dry run)')"
    case "$distro" in
        arch)   install_arch ;;
        debian) install_debian ;;
    esac
    fetch_uhd_images
    post_install_notes
}

main
