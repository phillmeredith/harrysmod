#!/bin/sh
# Set up the Sky Islands server beside Harry's. Run on the server as root, with the world
# already copied to /home/ubuntu/sky.mcworld. Safe to run again (it never touches /opt/harry-server
# except to read the allowlist and the Minecraft version).
set -eu
BR=https://raw.githubusercontent.com/phillmeredith/harrysmod/claude/project-thread-oqlzz2/server/sky
SKY=/opt/sky-server
WORLD_FILE=${1:-/home/ubuntu/sky.mcworld}
W="$SKY/data/worlds/Sky Islands"
say() { echo "== $*"; }

[ -f "$WORLD_FILE" ] || { echo "No world file at $WORLD_FILE. Copy it there first (scp)."; exit 1; }
mkdir -p "$SKY/data/worlds"
cd "$SKY"
curl -fsSL "$BR/compose.yml" -o compose.yml

if [ -d "$W" ]; then
  say "a Sky Islands world is already here; keeping it (delete $W by hand to replace it)"
else
  say "unpacking the world"
  mkdir -p "$W"
  python3 -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$WORLD_FILE" "$W"
  # an .mcworld may hold the world inside one folder; lift it up if so
  if [ ! -f "$W/level.dat" ]; then
    inner=$(find "$W" -mindepth 2 -maxdepth 2 -name level.dat | head -1)
    [ -n "$inner" ] || { echo "No level.dat in the world file"; exit 1; }
    d=$(dirname "$inner"); find "$d" -mindepth 1 -maxdepth 1 -exec mv {} "$W"/ \; ; rmdir "$d"
  fi
fi
cat "$W/levelname.txt" 2>/dev/null && echo

say "copying who may join from Harry's server"
for f in allowlist.json permissions.json; do
  [ -f "/opt/harry-server/data/$f" ] && cp "/opt/harry-server/data/$f" "$SKY/data/$f"
done
cat "$SKY/data/allowlist.json" 2>/dev/null | tr -d '\n' ; echo

say "using the same Minecraft version as Harry's server"
v=$(docker logs harry-bds 2>&1 | grep -o 'Version: [0-9.]*' | tail -1 | cut -d' ' -f2)
echo "MC_VERSION=${v:-LATEST}" > .env
cat .env

say "opening ports 19134/19135 on this machine"
for p in "tcp 19134" "udp 19134" "udp 19135"; do
  set -- $p
  iptables -C INPUT -p "$1" --dport "$2" -j ACCEPT 2>/dev/null || iptables -I INPUT 1 -p "$1" --dport "$2" -j ACCEPT
done
if command -v netfilter-persistent >/dev/null; then netfilter-persistent save >/dev/null 2>&1 || true
elif [ -d /etc/iptables ]; then iptables-save > /etc/iptables/rules.v4 || true; fi

say "starting the Sky Islands server (first start downloads Minecraft, about 3 minutes)"
docker compose pull -q bds
docker compose up -d --force-recreate bds
i=0; while [ $i -lt 60 ]; do
  sleep 5; i=$((i+1))
  docker logs sky-bds 2>&1 | grep -q "Server started" && break
done
docker logs sky-bds 2>&1 | grep -E "Using given version|Version:|Pack Stack|ERROR|Server started" | grep -v Recipes | head -15
docker ps --format "{{.Names}} {{.Status}}"
