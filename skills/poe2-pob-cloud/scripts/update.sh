#!/bin/bash
# อัปเดต PoB2 เป็นรุ่นล่าสุดที่ปล่อย (master) ถ้าใหม่กว่าที่ติดตั้ง แล้วทดสอบ ถ้าใช้ไม่ได้ให้ย้อนกลับ
R=/opt/pob2/pob
v() { grep -m1 -o 'Version number="[^"]*"' | cut -d'"' -f2; }
have=$(v < $R/manifest.xml)
new=$(curl -sf -m 20 https://raw.githubusercontent.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/master/manifest.xml | v)
[ -n "$new" ] || { echo "PoB $have (เช็กรุ่นใหม่ไม่ได้)"; exit 0; }
[ "$(printf '%s\n' "$have" "$new" | sort -V | tail -1)" = "$have" ] && { echo "PoB $have เป็นรุ่นล่าสุด"; exit 0; }
old=$(git -C $R rev-parse HEAD)
git -C $R fetch -q --depth 1 --filter=blob:none origin master && git -C $R checkout -q --detach FETCH_HEAD
if pob - new_build '{"class_name":"Witch","level":50}' get_stats '{"stats":["Life"]}' 2>&1 | grep -q '"Life":[1-9]'; then
  echo "อัปเดต PoB $have -> $new แล้ว"
else
  git -C $R checkout -q --detach "$old"; echo "PoB $new ใช้กับ MCP นี้ไม่ได้ ใช้ $have ต่อ"
fi
