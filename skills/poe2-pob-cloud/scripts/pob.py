"""pob BUILD stats                       stats and DPS of every skill group
pob BUILD diff CHANGE... [--each] [--save OUT]   apply changes in PoB, print before/after/%
  CHANGE: Gloves=item.txt (raw English item text) | OldGemId>NewGemId | +NODEID | -NODEID | level=60
  --each tests every change on its own, --save writes the changed build as a PoB code
pob BUILD TOOL [JSON]...              call MCP tools in order (BUILD "-" = no build)
pob tools [NAME]                      list tools / show one tool's schema"""
import asyncio, functools, json, os, re, sys
from xml.sax.saxutils import escape; from mcp import ClientSession, StdioServerParameters as Par
from mcp.client.stdio import stdio_client; from pob2_mcp import codes
STATS = ("Life EnergyShield Ward Mana Spirit SpiritUnreserved Str Dex Int Armour Evasion EffectiveBlockChance TotalEHP "
         "EffectiveMovementSpeedMod ChaosResist " + " ".join(f"{e}Resist {e}ResistOverCap" for e in ("Fire", "Cold", "Lightning"))
         + "".join(f" {e}MaximumHitTaken" for e in ("Physical", "Fire", "Cold", "Lightning", "Chaos"))).split()
def part(xml, tag, holder, attr):  # the active Spec or ItemSet
    n = re.search(rf'<{holder}\b[^>]*{attr}="(\d+)"', xml)[1]
    all_ = re.findall(rf"<{tag}\b.*?</{tag}>", xml, flags=re.S)
    return next((x for x in all_ if tag == "ItemSet" and re.match(rf'<[^>]*\bid="{n}"', x)), all_[int(n) - 1 if tag == "Spec" else 0])
def change(xml, c):
    if re.match(r"[+-]\d+$", c):
        keep = lambda m: [x for x in m[1].split(",") if x and x != c[1:]] + ([c[1:]] if c[0] == "+" else [])
        new = re.sub(r"<URL>.*?</URL>", "", spec := part(xml, "Spec", "Tree", "activeSpec"), flags=re.S)
        return xml.replace(spec, re.sub(r' nodes="([\d,]*)"', lambda m: f' nodes="{",".join(keep(m))}"', new, count=1))
    if ">" in c:
        old, new = (f'"{x}"' for x in c.split(">"))
        if old not in xml: sys.exit(old + " is not in the build")
        fix = lambda g: re.sub(r' (gemId|variantId|nameSpec)="[^"]*"', "", g).replace(old, new)
        return re.sub(r"<Gem [^>]*>", lambda m: fix(m[0]) if old in m[0] else m[0], xml)
    key, val = c.split("=", 1)
    if key == "level": return re.sub(r'(<Build [^>]*?\blevel=")\d+', r"\g<1>" + val, xml, count=1)
    items = part(xml, "ItemSet", "Items", "activeItemSet")
    rest = re.sub(rf'<Slot (?=[^>]*name="{re.escape(key)}")[^>]*?(/>|>.*?</Slot>)', "", items, flags=re.S)
    new = str(max(map(int, re.findall(r'<Item id="(\d+)"', xml)), default=0) + 1)
    xml = xml.replace(items, rest.replace("</ItemSet>", f'<Slot name="{key}" itemId="{new}"/></ItemSet>'))
    return xml.replace("<ItemSet ", f'<Item id="{new}">\n{escape(open(val).read().strip())}\n</Item>\n<ItemSet ', 1)
async def main(a):
    par = Par(command="/opt/pob2/venv/bin/pob2-mcp", args=["serve"], env=dict(os.environ))
    async with stdio_client(par, errlog=open("/tmp/pob-mcp.log", "a")) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        async def call(name, /, **kw): return "".join(c.text for c in (await s.call_tool(name, kw)).content)
        async def js(name, /, **kw): return json.loads(t) if (t := await call(name, **kw))[:1] == "{" else {}
        async def measure(xml):
            if (t := await call("load_build", source=xml))[:1] != "{": sys.exit(t)
            out = {k: v for k, v in (await js("get_stats", stats=STATS))["values"].items() if v}
            out["passives used"] = (info := await js("build_info"))["passivePoints"]["used"]
            for g in range(1, xml.count("<Skill ") + 1):
                if not await js("set_main_skill", group=g): continue
                name = (await js("build_info")).get("mainSkill")
                for who in ("player", "minion"):
                    v = (await js("get_stats", stats=["CombinedDPS"], actor=who)).get("values", {}).get("CombinedDPS")
                    if v: out[f"DPS {g} {name} ({who})"] = v
            return out, info["warnings"]
        if a[0] == "tools":
            for t in (await s.list_tools()).tools:
                if len(a) == 1: print(t.name, "-", (t.description or "").split("\n")[0][:110])
                elif t.name == a[1]: print(t.description, json.dumps(t.model_dump(by_alias=True)["inputSchema"]))
            return
        xml = "" if a[0] == "-" else open(a[0]).read().strip()
        if xml and xml[0] != "<": xml = codes.decode(xml)
        if a[1] in ("stats", "diff"):
            save = a.pop(a.index("--save") + 1) if "--save" in a else None
            (old, warn), todo = await measure(xml), [c for c in a[2:] if c[:2] != "--"]
            if not todo: return print(*(f"{k}: {v:,.2f}" for k, v in old.items()), f"warnings: {warn}", sep="\n")
            for batch in [[c] for c in todo] if "--each" in a else [todo]:
                new, warn = await measure(cur := functools.reduce(change, batch, xml))
                print("##", *batch, "\nstat | before | after | change")
                for k, x, y in ((k, old.get(k, 0), new.get(k, 0)) for k in {**old, **new}):
                    if abs(x - y) > 0.005: print(f"{k} | {x:,.1f} | {y:,.1f} |", f"{(y / x - 1) * 100:+.1f}%" if x else "new")
                for f in (c.split("=")[1] for c in batch if "=" in c and c[:6] != "level="):
                    mods = re.split(r"^[A-Z][\w ]+: .*$", open(f).read(), flags=re.M)[-1].strip()
                    bad = [m["line"] for m in (await js("parse_mod", text=mods)).get("results", []) if not m["supported"]]
                    if bad: print("NOT CALCULATED by PoB:", bad)
                print("warnings:", warn)
                if save: open(save, "w").write(codes.encode(cur))
            return
        if xml: await call("load_build", source=xml)
        while a[1:]:
            name = a.pop(1)
            print("##", name, "\n" + await call(name, **(json.loads(a.pop(1)) if a[1:] and a[1][0] == "{" else {})))
if len(sys.argv) < 2 or (sys.argv[1] != "tools" and len(sys.argv) < 3): sys.exit(__doc__)
asyncio.run(main(sys.argv[1:]))
