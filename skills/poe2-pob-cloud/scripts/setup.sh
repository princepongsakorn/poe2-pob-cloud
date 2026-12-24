#!/bin/bash
# PoB2 headless + pob2-mcp -> /opt/pob2, command: pob. Pinned commits, tested 2026-12-24
# pob = PoB 0.28.1 (calculations), pob26 = PoB 0.26.0 (build generator)
here=$(cd "$(dirname "$0")" && pwd)
(
set -e
[ -f /opt/pob2/.done ] && [ -f /opt/pob2/pob.py ] && exit 0
mkdir -p /opt/pob2 && cd /opt/pob2
cp "$here/pob.py" pob.py
get() {
  rm -rf "$2"
  git clone -q --depth 1 --filter=blob:none --no-checkout "https://github.com/$1" "$2"
  git -C "$2" sparse-checkout set --no-cone '/*' '!/src/TreeData/0_*' '!*.png' '!*.zst' '!*.dll'
  git -C "$2" fetch -q --depth 1 --filter=blob:none origin "$3"
  git -C "$2" checkout -q --detach "$3"
}
get robiral/path-of-building-2-mcp mcp a5226aa71b01e2629720bd3a6b7f1ae9b95187c6
get PathOfBuildingCommunity/PathOfBuilding-PoE2 pob cce19dded62c037ef570ebbcb7080dc18adb83cb
get PathOfBuildingCommunity/PathOfBuilding-PoE2 pob26 3d6df1a6600976d50131baa5698e606f31e51db5
python3 -m venv venv
venv/bin/pip -q --disable-pip-version-check install ./mcp
cat > /usr/local/bin/pob <<'SH'
#!/bin/sh
export POB_PATH="${POB_PATH:-/opt/pob2/pob}" POB2_MCP_HOME="${POB2_MCP_HOME:-/tmp/pob2-home}"
exec /opt/pob2/venv/bin/python /opt/pob2/pob.py "$@"
SH
chmod +x /usr/local/bin/pob
touch .done
)
[ $? -eq 0 ] || echo "PoB2 setup failed; the session continues without it"
