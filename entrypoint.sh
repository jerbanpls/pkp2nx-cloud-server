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
echo "Copy $CERT_DIR/ca.der to sdmc:/switch/ounce2nx/cloud_ca.der on each Switch."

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

if [ "$INSECURE_NO_AUTH" = "1" ]; then
    set -- "$@" --insecure-no-auth
fi

exec python /app/server.py "$@"
