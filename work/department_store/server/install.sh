#!/bin/sh
set -eu
test "$(id -u)" = 0 || { echo "Run sudo sh install.sh" >&2; exit 1; }
test "$(uname -m)" = aarch64 || { echo "This package is for Linux ARM64 (OCI A1)." >&2; exit 1; }
cd "$(dirname "$0")"
sha256sum -c SHA256SUMS
install -d -m 0755 /opt/shancheng
# Install via rename so restarting a running binary also works.
install -m 0755 godot /opt/shancheng/godot.next
install -m 0644 ShanchengServer.pck /opt/shancheng/ShanchengServer.pck.next
mv -f /opt/shancheng/godot.next /opt/shancheng/godot
mv -f /opt/shancheng/ShanchengServer.pck.next /opt/shancheng/ShanchengServer.pck
install -m 0644 shancheng.service /etc/systemd/system/shancheng.service
systemctl daemon-reload
systemctl enable shancheng.service
systemctl restart shancheng.service
for i in $(seq 1 30); do
    pid=$(systemctl show -p MainPID --value shancheng.service)
    if [ "$pid" -gt 0 ] && ss -Hlunp 'sport = :24735' | grep -Fq "pid=$pid,"; then
        echo "Shancheng is listening on UDP 24735 (PID $pid)."
        exit 0
    fi
    sleep 1
done
journalctl -u shancheng.service -n 30 --no-pager >&2
exit 1
