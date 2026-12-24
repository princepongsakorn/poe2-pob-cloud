# poe2-pob-cloud

Claude skill สำหรับรัน Path of Building 2 (PoB2) แบบ headless บน Linux ผ่าน [pob2-mcp](https://github.com/robiral/path-of-building-2-mcp) ใช้เทียบของ gem passive และบิลด์ Path of Exile 2 ได้ทุกอาชีพ แล้วรายงานผลเป็น %

## ติดตั้ง

ต้องมี `git`, `curl`, `python3` (พร้อม venv) และสิทธิ์เขียน `/opt` กับ `/usr/local/bin`

```bash
sudo bash skills/poe2-pob-cloud/scripts/setup.sh
```

ใช้เป็น skill ใน Claude Code: คัดลอกโฟลเดอร์ `skills/poe2-pob-cloud` ไปไว้ที่ `~/.claude/skills/`

## ใช้งาน

```bash
pob build.txt stats
pob build.txt diff "Gloves=item.txt"
pob build.txt diff "OldGemId>NewGemId" +123 -456 --each
pob tools
```

`build.txt` คือโค้ดหรือ XML ของ PoB ส่วน `item.txt` คือข้อความไอเทมภาษาอังกฤษแบบที่ PoB ใช้

## ไฟล์

| ไฟล์ | หน้าที่ |
|---|---|
| `SKILL.md` | คำสั่งของ skill |
| `scripts/setup.sh` | ติดตั้ง PoB2 กับ pob2-mcp ลง `/opt/pob2` (ล็อก commit ไว้) |
| `scripts/pob.py` | คำสั่ง `pob` |
| `scripts/update.sh` | อัปเดต PoB เป็นรุ่นล่าสุด และย้อนกลับถ้าใช้กับ MCP ไม่ได้ |

## ข้อจำกัด

- pob2-mcp ทำมาสำหรับ PoB 0.26.0 บน 0.28.1 ชุดทดสอบของมันผ่าน 330 จาก 395 ข้อ
- `generate_build` ใช้ได้กับ PoB 0.26.0 เท่านั้น (ติดตั้งไว้ที่ `/opt/pob2/pob26`)
- DPS ใช้เทียบทางเลือก ไม่ใช่ดาเมจจริงในเกม

repo นี้ไม่ได้รวมโค้ดของ PoB2 หรือ pob2-mcp สคริปต์จะดาวน์โหลดจากต้นทางตอนติดตั้ง
