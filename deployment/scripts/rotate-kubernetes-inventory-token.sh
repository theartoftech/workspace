#!/usr/bin/env bash
set -euo pipefail

TOKEN_FILE="${WM_TOKEN_FILE:-/home/jhaynes/workspace-monitor/runtime/lab-docker/data/runtime-secrets/kubernetes_inventory_token}"
RUNTIME_DIR="${WM_RUNTIME_DIR:-/home/jhaynes/workspace-monitor/runtime/lab-docker}"
RELEASE_DIR="${WM_RELEASE_DIR:-/home/jhaynes/workspace-monitor/release}"
K3S_BIN="${WM_K3S_BIN:-/usr/local/bin/k3s}"
CURL_BIN="${WM_CURL_BIN:-/usr/bin/curl}"
COMPOSE_BIN="${WM_COMPOSE_BIN:-/snap/docker/current/usr/libexec/docker/cli-plugins/docker-compose}"
DOCKER_BIN="${WM_DOCKER_BIN:-/usr/bin/docker}"
EXPECTED_UID="${WM_EXPECTED_UID:-10001}"
EXPECTED_GID="${WM_EXPECTED_GID:-10001}"
ROTATE_AFTER_SECONDS="${WM_ROTATE_AFTER_SECONDS:-432000}"
HEALTH_RETRY_SECONDS="${WM_HEALTH_RETRY_SECONDS:-2}"
KUBERNETES_API_URL="${WM_KUBERNETES_API_URL:-https://192.168.86.246:6443}"
KUBERNETES_CA_FILE="${WM_KUBERNETES_CA_FILE:-/var/lib/rancher/k3s/server/tls/server-ca.crt}"
SERVICE_ACCOUNT="system:serviceaccount:monitoring:workspace-monitor-inventory"
NEXT_FILE="${TOKEN_FILE}.next"
PREVIOUS_FILE="${TOKEN_FILE}.previous"
LOCK_DIR="${TOKEN_FILE}.rotation.lock"

usage() {
    cat <<'USAGE'
Usage: workspace-monitor-rotate-kubernetes-inventory-token <command>

Commands:
  plan    Report whether the current credential is due for rotation; read-only.
  verify  Validate the installed credential and inventory API runtime; read-only.
  rotate  Rotate at age five days, issue a seven-day credential, and verify rollback safety.
  help    Show this help.

The command never prints credential content. The systemd timer invokes rotate daily;
rotate is a non-mutating no-op until the installed credential is at least five days old.
USAGE
}

fail() {
    echo "$*" >&2
    exit 1
}

require_command_file() {
    local path="$1"
    [[ -x "$path" ]] || fail "Required executable is unavailable: $path"
}

portable_stat() {
    local format_gnu="$1"
    local format_bsd="$2"
    local path="$3"
    local value
    if value="$(stat -c "$format_gnu" -- "$path" 2>/dev/null)"; then
        printf '%s' "$value"
        return 0
    fi
    stat -f "$format_bsd" -- "$path"
}

validate_configuration() {
    [[ "$EXPECTED_UID" =~ ^[0-9]+$ ]] || fail "WM_EXPECTED_UID must be numeric."
    [[ "$EXPECTED_GID" =~ ^[0-9]+$ ]] || fail "WM_EXPECTED_GID must be numeric."
    [[ "$ROTATE_AFTER_SECONDS" =~ ^[1-9][0-9]*$ ]] || fail "WM_ROTATE_AFTER_SECONDS must be positive."
    [[ "$HEALTH_RETRY_SECONDS" =~ ^[0-9]+$ ]] || fail "WM_HEALTH_RETRY_SECONDS must be non-negative."
    [[ "$TOKEN_FILE" == /* && "$RUNTIME_DIR" == /* && "$RELEASE_DIR" == /* ]] || \
        fail "Runtime, release, and credential paths must be absolute."
    if [[ "${WM_ROTATION_TEST_MODE:-0}" != "1" ]]; then
        [[ "$TOKEN_FILE" == "/home/jhaynes/workspace-monitor/runtime/lab-docker/data/runtime-secrets/kubernetes_inventory_token" ]] || \
            fail "Production credential path does not match the approved lab target."
        [[ "$RUNTIME_DIR" == "/home/jhaynes/workspace-monitor/runtime/lab-docker" ]] || \
            fail "Production runtime path does not match the approved lab target."
        [[ "$RELEASE_DIR" == "/home/jhaynes/workspace-monitor/release" ]] || \
            fail "Production release path does not match the approved lab target."
    fi
}

require_privileged_execution() {
    if [[ "${WM_ROTATION_TEST_MODE:-0}" != "1" && "$(id -u)" != "0" ]]; then
        fail "This operation must run as root on the approved lab host."
    fi
}

validate_token_metadata() {
    local path="$1"
    [[ -f "$path" && ! -L "$path" ]] || fail "The Kubernetes inventory credential must be a regular, non-symlink file."
    [[ -s "$path" ]] || fail "The Kubernetes inventory credential is empty."
    local mode uid gid
    mode="$(portable_stat '%a' '%Lp' "$path")"
    uid="$(portable_stat '%u' '%u' "$path")"
    gid="$(portable_stat '%g' '%g' "$path")"
    [[ "$mode" == "400" ]] || fail "The Kubernetes inventory credential must have mode 0400."
    [[ "$uid" == "$EXPECTED_UID" && "$gid" == "$EXPECTED_GID" ]] || \
        fail "The Kubernetes inventory credential owner does not match the inventory API identity."
}

token_age_seconds() {
    local modified now
    modified="$(portable_stat '%Y' '%m' "$TOKEN_FILE")"
    now="$(date +%s)"
    [[ "$modified" =~ ^[0-9]+$ && "$now" =~ ^[0-9]+$ ]] || fail "Unable to calculate credential age."
    (( now >= modified )) || fail "The Kubernetes inventory credential timestamp is in the future."
    printf '%s' "$((now - modified))"
}

is_due() {
    local age
    age="$(token_age_seconds)"
    (( age >= ROTATE_AFTER_SECONDS ))
}

validate_rbac() {
    local verb resource namespace result status
    local allowed=(
        "list|deployments|default"
        "list|deployments|cpq-test"
        "list|deployments|cpq-test-services"
        "list|statefulsets|cpq-test-services"
        "get|pods/log|default"
        "get|pods/log|cpq-test-services"
        "list|nodes|"
    )
    local denied=(
        "create|deployments|default"
        "update|deployments|default"
        "patch|deployments|default"
        "delete|deployments|default"
        "create|pods/exec|default"
        "create|pods/attach|default"
        "list|secrets|default"
        "list|secrets|cpq-test-services"
    )
    local check
    for check in "${allowed[@]}"; do
        IFS='|' read -r verb resource namespace <<<"$check"
        if [[ -n "$namespace" ]]; then
            if result="$($K3S_BIN kubectl auth can-i --as="$SERVICE_ACCOUNT" "$verb" "$resource" -n "$namespace")"; then
                status=0
            else
                status=$?
            fi
        else
            if result="$($K3S_BIN kubectl auth can-i --as="$SERVICE_ACCOUNT" "$verb" "$resource")"; then
                status=0
            else
                status=$?
            fi
        fi
        [[ "$status" == "0" && "$result" == "yes" ]] || fail "Required Kubernetes read permission is unavailable: $verb $resource."
    done
    for check in "${denied[@]}"; do
        IFS='|' read -r verb resource namespace <<<"$check"
        if result="$($K3S_BIN kubectl auth can-i --as="$SERVICE_ACCOUNT" "$verb" "$resource" -n "$namespace")"; then
            status=0
        else
            status=$?
        fi
        [[ "$status" == "1" && "$result" == "no" ]] || fail "Kubernetes inventory permission exceeds the approved read-only boundary or could not be verified: $verb $resource."
    done
}

validate_token_live() {
    local path="$1"
    {
        printf 'silent\nshow-error\nfail\n'
        printf 'cacert = "%s"\n' "$KUBERNETES_CA_FILE"
        printf 'header = "Authorization: Bearer '
        tr -d '\r\n' <"$path"
        printf '"\n'
        printf 'url = "%s/apis/apps/v1/namespaces/cpq-test/deployments/application"\n' "$KUBERNETES_API_URL"
    } | "$CURL_BIN" --config - >/dev/null
}

read_revision() {
    local revision_file="${RUNTIME_DIR}/portal-revision"
    [[ -f "$revision_file" && ! -L "$revision_file" ]] || fail "The deployed candidate revision file is unavailable."
    local revision
    IFS= read -r revision <"$revision_file" || true
    [[ "$revision" =~ ^candidate-[0-9a-f]{64}$ ]] || fail "The deployed candidate revision is invalid."
    printf '%s' "$revision"
}

recreate_inventory_api() {
    local revision compose_dir compose_file env_file
    revision="$(read_revision)"
    compose_dir="${RELEASE_DIR}/deploy/compose/lab-observability"
    compose_file="${compose_dir}/compose.yaml"
    env_file="${RUNTIME_DIR}/.env"
    [[ -f "$compose_file" && -f "$env_file" ]] || fail "The approved Compose release or runtime environment file is unavailable."
    env PORTAL_BUILD_REVISION="$revision" MONITORING_ENV_FILE="$env_file" \
        "$COMPOSE_BIN" \
        --project-name lab-observability \
        --env-file "$env_file" \
        --project-directory "$compose_dir" \
        -f "$compose_file" \
        up -d --no-deps --no-build --force-recreate inventory-api
}

verify_runtime() {
    local attempt health evidence
    for attempt in 1 2 3 4 5; do
        health="$($DOCKER_BIN inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}missing{{end}}' lab-observability-inventory-api-1 2>/dev/null || true)"
        [[ "$health" == "healthy" ]] && break
        [[ "$attempt" == "5" ]] && fail "The inventory API did not become healthy after credential rotation."
        sleep "$HEALTH_RETRY_SECONDS"
    done
    "$CURL_BIN" --silent --show-error --fail http://127.0.0.1:3100/healthz >/dev/null
    evidence="$($DOCKER_BIN exec lab-observability-inventory-api-1 node -e '
const fs = require("node:fs");
const https = require("node:https");
const token = fs.readFileSync("/run/secrets/kubernetes_inventory_token", "utf8").trim();
const ca = fs.readFileSync(process.env.NODE_EXTRA_CA_CERTS, "utf8");
const endpoint = new URL("/apis/apps/v1/namespaces/cpq-test/deployments/application", process.env.KUBERNETES_API_URL);
const request = https.request(endpoint, { method: "GET", ca, headers: { authorization: `Bearer ${token}` } }, response => { console.log(`kubernetes_http_status=${response.statusCode}`); response.resume(); });
request.on("error", () => process.exit(2));
request.end();
')"
    [[ "$evidence" == "kubernetes_http_status=200" ]] || fail "The inventory API cannot retrieve the approved Kubernetes workload evidence."
}

rollback_token() {
    if [[ -f "$PREVIOUS_FILE" && ! -L "$PREVIOUS_FILE" ]]; then
        mv -f -- "$PREVIOUS_FILE" "$TOKEN_FILE"
        chmod 0400 "$TOKEN_FILE"
        chown "$EXPECTED_UID:$EXPECTED_GID" "$TOKEN_FILE"
    fi
}

perform_rotation() {
    [[ ! -e "$NEXT_FILE" && ! -e "$PREVIOUS_FILE" ]] || \
        fail "A stale rotation artifact exists; refusing to overwrite possible recovery evidence."
    mkdir "$LOCK_DIR" 2>/dev/null || fail "Another credential rotation is already running."
    trap 'rm -f -- "$NEXT_FILE"; rmdir "$LOCK_DIR" 2>/dev/null || true' EXIT

    validate_rbac
    umask 0077
    "$K3S_BIN" kubectl --namespace monitoring create token workspace-monitor-inventory --duration=168h >"$NEXT_FILE"
    [[ -s "$NEXT_FILE" ]] || fail "Kubernetes issued an empty inventory credential."
    chmod 0400 "$NEXT_FILE"
    chown "$EXPECTED_UID:$EXPECTED_GID" "$NEXT_FILE"
    validate_token_metadata "$NEXT_FILE"
    validate_token_live "$NEXT_FILE" || fail "The newly issued Kubernetes inventory credential failed live validation."

    cp -p -- "$TOKEN_FILE" "$PREVIOUS_FILE"
    mv -- "$NEXT_FILE" "$TOKEN_FILE"
    if ! recreate_inventory_api; then
        rollback_token
        recreate_inventory_api >/dev/null 2>&1 || true
        fail "Inventory API replacement failed; the previous credential was restored."
    fi
    if ! verify_runtime; then
        rollback_token
        recreate_inventory_api >/dev/null 2>&1 || true
        fail "Post-rotation verification failed; the previous credential was restored."
    fi
    rm -f -- "$PREVIOUS_FILE"
    echo "Kubernetes inventory credential rotated and verified successfully."
}

COMMAND="${1:-}"
case "$COMMAND" in
    help|-h|--help)
        usage
        ;;
    plan)
        validate_configuration
        validate_token_metadata "$TOKEN_FILE"
        age="$(token_age_seconds)"
        if (( age >= ROTATE_AFTER_SECONDS )); then
            echo "Kubernetes inventory credential is due for rotation (age: ${age} seconds)."
        else
            echo "Kubernetes inventory credential is not due for rotation (age: ${age} seconds)."
        fi
        ;;
    verify)
        validate_configuration
        require_privileged_execution
        require_command_file "$CURL_BIN"
        require_command_file "$DOCKER_BIN"
        validate_token_metadata "$TOKEN_FILE"
        validate_token_live "$TOKEN_FILE" || fail "The installed Kubernetes inventory credential failed live validation."
        verify_runtime
        echo "Kubernetes inventory credential and runtime verification passed."
        ;;
    rotate)
        validate_configuration
        require_privileged_execution
        validate_token_metadata "$TOKEN_FILE"
        if ! is_due; then
            echo "Kubernetes inventory credential is not due for rotation."
            exit 0
        fi
        require_command_file "$K3S_BIN"
        require_command_file "$CURL_BIN"
        require_command_file "$COMPOSE_BIN"
        require_command_file "$DOCKER_BIN"
        perform_rotation
        ;;
    *)
        usage >&2
        exit 2
        ;;
esac
