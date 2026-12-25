#!/bin/sh
set -eu

CERT_DIR="${CERT_DIR:-/certs}"
DATA_DIR="${DATA_DIR:-/data}"
BIND_IP="${BIND_IP:-0.0.0.0}"
TLS_PORTS="${TLS_PORTS:-443,8443}"
HTTP_PORT="${HTTP_PORT:-8080}"
STUN_PORT="${STUN_PORT:-3478}"
SERVER_IP="${SERVER_IP:-}"
INSECURE_NO_AUTH="${INSECURE_NO_AUTH:-1}"
REGEN_SERVER_CERT="${REGEN_SERVER_CERT:-0}"
# Optional TURN relay for players whose emulator lets game traffic out only to one relay (Eglantine's private_server_relay).
# 0 = off. On: SERVER_IP:TURN_PORT is handed out with the ICE servers, and coturn (the "turn" profile of docker-compose.yml) reads
# the config written below. Consoles and phones keep their direct home-network paths; only relay candidates are added.
TURN_PORT="${TURN_PORT:-0}"
TURN_RELAY_PORTS="${TURN_RELAY_PORTS:-49160-49200}"

mkdir -p "$CERT_DIR" "$DATA_DIR"
chmod 700 "$CERT_DIR" "$DATA_DIR"

if [ ! -f "$CERT_DIR/ca.key" ] || [ ! -f "$CERT_DIR/ca.crt" ]; then
    echo "Generating new local Root CA in $CERT_DIR ..."
    openssl req -x509 -new -newkey rsa:2048 -nodes -sha256 -days 3650 \
        -config /app/ca.cnf -keyout "$CERT_DIR/ca.key" -out "$CERT_DIR/ca.crt"
    chmod 600 "$CERT_DIR/ca.key"
fi

if [ ! -f "$CERT_DIR/ca.der" ] || [ "$CERT_DIR/ca.crt" -nt "$CERT_DIR/ca.der" ]; then
    openssl x509 -in "$CERT_DIR/ca.crt" -outform der -out "$CERT_DIR/ca.der"
fi

if [ ! -f "$CERT_DIR/server.key" ] || [ ! -f "$CERT_DIR/server.crt" ] || [ "$REGEN_SERVER_CERT" = "1" ]; then
    echo "Generating server certificate in $CERT_DIR ..."
    CNF_TMP="/tmp/server.generated.cnf"
    cp /app/server.cnf "$CNF_TMP"
    if [ -n "$SERVER_IP" ]; then
        printf 'IP.2 = %s\n' "$SERVER_IP" >> "$CNF_TMP"
    fi
    openssl req -new -newkey rsa:2048 -nodes -sha256 -config "$CNF_TMP" \
        -keyout "$CERT_DIR/server.key" -out /tmp/server.csr
    openssl x509 -req -sha256 -days 3650 -in /tmp/server.csr \
        -CA "$CERT_DIR/ca.crt" -CAkey "$CERT_DIR/ca.key" -CAcreateserial \
        -extfile "$CNF_TMP" -extensions v3_req -out "$CERT_DIR/server.crt"
    chmod 600 "$CERT_DIR/server.key"
    rm -f /tmp/server.csr "$CNF_TMP"
fi

CA_FP="$(openssl x509 -in "$CERT_DIR/ca.crt" -noout -fingerprint -sha256 | cut -d= -f2)"
echo "Local CA ready ($CERT_DIR/ca.der, SHA256=$CA_FP). Keep ca.key and server.key private."
echo "Copy $CERT_DIR/ca.der to sdmc:/switch/pkp2nx/cloud_ca.der on each Switch."

set -- --bind "$BIND_IP" --cert "$CERT_DIR/server.crt" --key "$CERT_DIR/server.key" --data-dir "$DATA_DIR"

OLD_IFS="$IFS"
IFS=","
for p in $TLS_PORTS; do
    p="$(printf '%s' "$p" | tr -d ' ')"
    [ -n "$p" ] && set -- "$@" --port "$p"
done
IFS="$OLD_IFS"

if [ "$HTTP_PORT" != "0" ] && [ -n "$HTTP_PORT" ]; then
    set -- "$@" --http-port "$HTTP_PORT"
fi

if [ "$STUN_PORT" != "0" ] && [ -n "$STUN_PORT" ]; then
    set -- "$@" --stun-port "$STUN_PORT"
    if [ -n "$SERVER_IP" ]; then
        set -- "$@" --stun "${SERVER_IP}:${STUN_PORT}"
    fi
else
    set -- "$@" --stun-port 0
fi

if [ "$TURN_PORT" != "0" ] && [ -n "$TURN_PORT" ]; then
    [ -n "$SERVER_IP" ] || { echo "TURN_PORT needs SERVER_IP (the address players reach the relay on)." >&2; exit 1; }
    TURN_MIN="${TURN_RELAY_PORTS%-*}"
    TURN_MAX="${TURN_RELAY_PORTS#*-}"
    if [ ! -s "$CERT_DIR/turn.secret" ]; then
        openssl rand -hex 32 > "$CERT_DIR/turn.secret"
        chmod 600 "$CERT_DIR/turn.secret"
    fi
    # coturn's config, rewritten on every start so it follows the settings above. Peers are limited to home network
    # ranges: the relay never reaches the internet.
    umask 077
    {
        echo "listening-port=$TURN_PORT"
        echo "external-ip=$SERVER_IP"
        echo "min-port=$TURN_MIN"
        echo "max-port=$TURN_MAX"
        echo "use-auth-secret"
        echo "static-auth-secret=$(cat "$CERT_DIR/turn.secret")"
        echo "realm=pkp2nx.home"
        echo "fingerprint"
        echo "no-tls"
        echo "denied-peer-ip=0.0.0.0-255.255.255.255"
        echo "denied-peer-ip=::-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff"
        echo "allowed-peer-ip=10.0.0.0-10.255.255.255"
        echo "allowed-peer-ip=172.16.0.0-172.31.255.255"
        echo "allowed-peer-ip=192.168.0.0-192.168.255.255"
        echo "allowed-peer-ip=100.64.0.0-100.127.255.255"
    } > "$CERT_DIR/turnserver.conf"
    umask 022
    set -- "$@" --turn "${SERVER_IP}:${TURN_PORT}" --turn-secret-file "$CERT_DIR/turn.secret"
    echo "TURN relay $SERVER_IP:$TURN_PORT (relay ports $TURN_RELAY_PORTS). Emulator relay setting: $SERVER_IP:$TURN_PORT,$TURN_RELAY_PORTS"
fi

if [ "$INSECURE_NO_AUTH" = "1" ]; then
    set -- "$@" --insecure-no-auth
fi

exec python /app/server.py "$@"
