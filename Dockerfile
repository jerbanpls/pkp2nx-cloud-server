FROM python:3.12-alpine

LABEL org.opencontainers.image.title="PKP2NX Private Cloud Server" \
      org.opencontainers.image.description="Self-hosted LAN NPLN backend for PKP2NX Cloud Islands" \
      org.opencontainers.image.source="https://github.com/jerbanpls/pkp2nx-cloud-server" \
      org.opencontainers.image.licenses="GPL-3.0-or-later"

RUN apk add --no-cache openssl

WORKDIR /app
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm -f /tmp/requirements.txt

COPY LICENSE README.md ca.cnf server.cnf server.py campaign_store.py /app/
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh && mkdir -p /certs /data

VOLUME ["/certs", "/data"]
EXPOSE 443/tcp 8443/tcp 8080/tcp 3478/udp
STOPSIGNAL SIGINT

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
