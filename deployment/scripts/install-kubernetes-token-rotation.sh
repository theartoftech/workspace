#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ROTATION_SOURCE="${ROOT_DIR}/deployment/scripts/rotate-kubernetes-inventory-token.sh"
SERVICE_SOURCE="${ROOT_DIR}/deployment/systemd/workspace-monitor-kubernetes-token-rotation.service"
TIMER_SOURCE="${ROOT_DIR}/deployment/systemd/workspace-monitor-kubernetes-token-rotation.timer"
ROTATION_TARGET="/usr/local/sbin/workspace-monitor-rotate-kubernetes-inventory-token"
SERVICE_TARGET="/etc/systemd/system/workspace-monitor-kubernetes-token-rotation.service"
TIMER_TARGET="/etc/systemd/system/workspace-monitor-kubernetes-token-rotation.timer"
COMMAND=""
CONFIRM_INSTALL=""

usage() {
    cat <<'USAGE'
Usage: deployment/scripts/install-kubernetes-token-rotation.sh <command> [options]

Commands:
  plan      Validate installation sources and the approved lab paths; read-only.
  install   Install and enable the daily rotation timer. Requires exact confirmation.
  verify    Verify the installed files and active timer; read-only.
  help      Show this help.

Options:
  --confirm-install lab-docker   Required for install.
USAGE
}

fail() {
    echo "$*" >&2
    exit 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        plan|install|verify)
            [[ -z "$COMMAND" ]] || fail "Only one command may be supplied."
            COMMAND="$1"
            ;;
        help|-h|--help)
            usage
            exit 0
            ;;
        --confirm-install)
            [[ -n "${2:-}" && "${2:-}" != --* ]] || fail "--confirm-install requires a value."
            CONFIRM_INSTALL="$2"
            shift
            ;;
        *)
            fail "Unknown option: $1"
            ;;
    esac
    shift
done

[[ -n "$COMMAND" ]] || fail "A command is required. Run with help for usage."
if [[ "$COMMAND" == "install" && "$CONFIRM_INSTALL" != "lab-docker" ]]; then
    fail "Refusing installation. Rerun with --confirm-install lab-docker after reviewing plan output."
fi

validate_sources() {
    [[ -f "$ROTATION_SOURCE" && -f "$SERVICE_SOURCE" && -f "$TIMER_SOURCE" ]] || \
        fail "The versioned rotation script and systemd units must be present together."
    bash -n "$ROTATION_SOURCE"
    grep -Fq 'ProtectSystem=strict' "$SERVICE_SOURCE" || fail "The service hardening policy is incomplete."
    grep -Fq 'Persistent=true' "$TIMER_SOURCE" || fail "The persistent timer policy is incomplete."
}

verify_installed() {
    [[ -x "$ROTATION_TARGET" ]] || fail "The installed rotation command is unavailable."
    [[ -f "$SERVICE_TARGET" && -f "$TIMER_TARGET" ]] || fail "The installed systemd units are unavailable."
    cmp -s "$ROTATION_SOURCE" "$ROTATION_TARGET" || fail "The installed rotation command differs from the reviewed source."
    cmp -s "$SERVICE_SOURCE" "$SERVICE_TARGET" || fail "The installed service unit differs from the reviewed source."
    cmp -s "$TIMER_SOURCE" "$TIMER_TARGET" || fail "The installed timer unit differs from the reviewed source."
    systemctl is-enabled --quiet workspace-monitor-kubernetes-token-rotation.timer || fail "The rotation timer is not enabled."
    systemctl is-active --quiet workspace-monitor-kubernetes-token-rotation.timer || fail "The rotation timer is not active."
}

validate_sources
case "$COMMAND" in
    plan)
        "$ROTATION_SOURCE" plan
        echo "Rotation installer plan passed; no files or services were changed."
        ;;
    install)
        [[ "$(id -u)" == "0" ]] || fail "Installation must run as root on the approved lab host."
        install -o root -g root -m 0750 "$ROTATION_SOURCE" "$ROTATION_TARGET"
        install -o root -g root -m 0644 "$SERVICE_SOURCE" "$SERVICE_TARGET"
        install -o root -g root -m 0644 "$TIMER_SOURCE" "$TIMER_TARGET"
        systemctl daemon-reload
        systemctl enable --now workspace-monitor-kubernetes-token-rotation.timer
        systemctl start workspace-monitor-kubernetes-token-rotation.service
        verify_installed
        echo "Kubernetes inventory credential rotation timer installed and verified."
        ;;
    verify)
        verify_installed
        "$ROTATION_TARGET" verify
        echo "Kubernetes inventory credential rotation installation verification passed."
        ;;
esac
