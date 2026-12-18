import sys, time, json, traceback
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from rcon_client import Rcon
from snbt import parse_chest, item_id, item_count, modern_container, legacy_container

CHEST = "0 100 0"
HOP = "0 101 0"
STONE = "minecraft:stone"
DIRT = "minecraft:dirt"

class Runner:
    def __init__(self, family):
        self.family = family  # 'legacy' or 'modern'
        self.rc = Rcon(port=int(__import__('os').environ.get('SL_RCON_PORT', '25575')))
        self.results = []
        self.cmd("forceload add 0 0")
        self.cmd("forceload add 1 0")

    def cmd(self, c):
        return self.rc.cmd(c)

    def clear(self):
        self.cmd("fill 0 99 0 2 103 0 minecraft:air")

    def reset(self, chest_slots=None, hopper_item=None, blocks=None):
        self.clear()
        for (x, y, z, block) in (blocks or [(0, 100, 0, "minecraft:chest"), (0, 101, 0, "minecraft:hopper[facing=down]")]):
            r = self.cmd(f"setblock {x} {y} {z} {block}")
        chest_slots = chest_slots or {}
        for slot, item in chest_slots.items():
            r = self.cmd(f"item replace block {CHEST} container.{slot} with {item}")
            if "Replaced" not in r and "replaced" not in r.lower():
                print("  setup slot failed:", slot, item[:80], "=>", r.strip()[:200])
        if hopper_item:
            r = self.cmd(f"item replace block {HOP} container.0 with {hopper_item}")
            if "Replaced" not in r and "replaced" not in r.lower():
                print("  setup hopper failed:", hopper_item[:80], "=>", r.strip()[:200])

    def wait_hopper_count(self, target, timeout=15.0):
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            slots = self.hopper_slots()
            total = sum(item_count(e) for e in slots.values())
            last = total
            if total == target:
                return True
            time.sleep(0.35)
        print("  hopper wait timeout: wanted", target, "got", last)
        return False

    def chest(self):
        text = self.cmd(f"data get block {CHEST}")
        root, slots = parse_chest(text)
        return root, slots

    def hopper_slots(self):
        text = self.cmd(f"data get block {HOP}")
        root, slots = parse_chest(text)
        return slots

    def shulker_box(self, contents=None, named=None):
        if self.family == 'legacy':
            nbt = ""
            if contents is not None:
                entries = []
                for slot, item, count in contents:
                    entries.append(f'{{Slot:{slot}b,id:"minecraft:{item}",Count:{count}b}}')
                nbt += "BlockEntityTag:{Items:[" + ",".join(entries) + "]}"
            if named is not None:
                if nbt: nbt += ","
                nbt += 'display:{Name:\'{"text":"' + named + '"}\'}'
            return "minecraft:shulker_box" + ("{" + nbt + "}" if nbt else "")
        else:
            parts = []
            if contents is not None:
                entries = []
                for slot, item, count in contents:
                    entries.append(f'{{slot:{slot},item:{{id:"minecraft:{item}",count:{count}}}}}')
                parts.append("container=[" + ",".join(entries) + "]")
            if named is not None:
                parts.append('custom_name=\'"' + named + '"\'')
            return "minecraft:shulker_box" + ("[" + ",".join(parts) + "]" if parts else "")

    def contents(self, entry):
        if self.family == 'legacy':
            return legacy_container(entry)
        return modern_container(entry)

    def check_contents(self, entry, expected):
        got = self.contents(entry)
        # expected: dict slot -> (item_id, count)
        if set(got.keys()) != set(expected.keys()):
            return False
        for slot, (iid, cnt) in expected.items():
            e = got[slot]
            if item_id(e) != iid or item_count(e) != cnt:
                return False
        return True

    def record(self, name, ok, detail=""):
        self.results.append({"name": name, "ok": bool(ok), "detail": detail[:800] if detail else ""})
        print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail[:500]) if not ok else ""))

    def summary(self):
        passed = sum(1 for r in self.results if r["ok"])
        print(f"SUMMARY {passed}/{len(self.results)}")
        return passed, len(self.results)

    def close(self):
        self.rc.close()


def run(family):
    r = Runner(family)
    def w(target=0):
        r.wait_hopper_count(target, timeout=15.0)

    try:
        # setup validation
        r.reset({0: r.shulker_box([(0, "stone", 60)])})
        root, slots = r.chest()
        pre = slots.get(0)
        pre_ok = pre is not None and item_id(pre) == "minecraft:shulker_box" and r.check_contents(pre, {0: ("minecraft:stone", 60)})
        r.record("setup: prefilled shulker command works", pre_ok, str(root)[:400])
        if not pre_ok:
            r.close()
            return r

        # A: empty shulker gets items
        r.reset({0: "minecraft:shulker_box"}, "minecraft:stone 5")
        w(0)
        root, slots = r.chest()
        hopper_after = r.hopper_slots()
        ok = (set(slots.keys()) == {0} and item_id(slots[0]) == "minecraft:shulker_box"
              and r.check_contents(slots[0], {0: ("minecraft:stone", 5)}) and not hopper_after)
        r.record("A: empty Shulker Box receives hopper items", ok, str(root))

        # B: merge into existing internal stack
        r.reset({0: r.shulker_box([(0, "stone", 60)])}, "minecraft:stone 1")
        w(0)
        root, slots = r.chest()
        ok = r.check_contents(slots[0], {0: ("minecraft:stone", 61)})
        r.record("B: matches existing internal stack", ok, str(root))

        # C: multiple shulkers, chest full, first one space
        first_contents = [(i, "stone", 64) for i in range(26)] + [(26, "stone", 63)]
        chest_c = {0: r.shulker_box(first_contents), 1: "minecraft:shulker_box"}
        for i in range(2, 27):
            chest_c[i] = "minecraft:stone 64"
        r.reset(chest_c, "minecraft:stone 3")
        w(0)
        root, slots = r.chest()
        exp_first = {i: ("minecraft:stone", 64) for i in range(27)}
        ok = (set(slots.keys()) == set(range(27))
              and r.check_contents(slots[0], exp_first)
              and r.check_contents(slots[1], {0: ("minecraft:stone", 2)})
              and all(item_id(slots[i]) == "minecraft:stone" and item_count(slots[i]) == 64 for i in range(2, 27))
              and not r.hopper_slots())
        r.record("C: continues to next Shulker Box; chest with no free normal slots", ok, str(root))
        if not ok:
            print("  C slot1 contents:", r.contents(slots.get(1, {})) if 1 in slots else None)

        # D: different available space
        full = r.shulker_box([(i, "stone", 64) for i in range(27)])
        two_space = r.shulker_box([(i, "stone", 64) for i in range(26)] + [(26, "stone", 62)])
        r.reset({0: full, 1: two_space, 2: "minecraft:shulker_box"}, "minecraft:stone 5")
        w(0)
        root, slots = r.chest()
        exp_two = {i: ("minecraft:stone", 64) for i in range(27)}
        ok = (r.check_contents(slots[0], exp_two) and r.check_contents(slots[1], exp_two)
              and r.check_contents(slots[2], {0: ("minecraft:stone", 3)}) and not r.hopper_slots())
        r.record("D: skips full box and uses boxes with different free space", ok, str(root))

        # E: new item type uses next internal slot
        r.reset({0: r.shulker_box([(0, "dirt", 1)])}, "minecraft:stone 1")
        w(0)
        root, slots = r.chest()
        ok = r.check_contents(slots[0], {0: ("minecraft:dirt", 1), 1: ("minecraft:stone", 1)})
        r.record("E: incoming item needing a new internal slot", ok, str(root))

        # F: partial fit leaves remainder in hopper (hopper sends 1 at a time)
        nearly = [(i, "stone", 64) for i in range(26)] + [(26, "stone", 63)]
        chest_f = {0: r.shulker_box(nearly)}
        for i in range(1, 27):
            chest_f[i] = "minecraft:stone 64"
        r.reset(chest_f, "minecraft:stone 2")
        w(1)
        time.sleep(0.5)
        root, slots = r.chest()
        hop = r.hopper_slots()
        ok = (r.check_contents(slots[0], exp_two)
              and len(hop) == 1 and item_count(hop.get(0, {})) == 1 and item_id(hop.get(0, {})) == "minecraft:stone")
        r.record("F: partial fit leaves remainder in hopper, chest full", ok, str(root) + " HOPPER=" + str(hop))

        # G: no shulker -> normal chest insertion
        r.reset({0: "minecraft:stone 63"}, "minecraft:dirt 1")
        w(0)
        root, slots = r.chest()
        ok = (item_id(slots.get(0, {})) == "minecraft:stone" and item_count(slots.get(0, {})) == 63
              and item_id(slots.get(1, {})) == "minecraft:dirt" and item_count(slots.get(1, {})) == 1)
        r.record("G: no Shulker Box -> normal chest insertion", ok, str(root))

        # H: all shulkers full -> normal chest insertion
        r.reset({0: full}, "minecraft:stone 1")
        w(0)
        root, slots = r.chest()
        ok = (r.check_contents(slots[0], exp_two)
              and item_id(slots.get(1, {})) == "minecraft:stone" and item_count(slots.get(1, {})) == 1)
        r.record("H: all Shulker Boxes full -> normal chest insertion", ok, str(root))

        # I: custom name and existing contents preserved
        r.reset({0: r.shulker_box([(0, "dirt", 7)], named="My Box")}, "minecraft:stone 1")
        w(0)
        root, slots = r.chest()
        raw = json.dumps(root)
        ok = ("My Box" in raw and r.check_contents(slots[0], {0: ("minecraft:dirt", 7), 1: ("minecraft:stone", 1)}))
        r.record("I: custom name and existing contents preserved", ok, raw[:600])

        # J: do not put shulker box inside shulker box
        r.reset({0: "minecraft:shulker_box"}, "minecraft:shulker_box 1")
        w(0)
        root, slots = r.chest()
        ok = (set(slots.keys()) == {0, 1} and item_id(slots[1]) == "minecraft:shulker_box"
              and r.contents(slots[0]) == {})
        r.record("J: Shulker Box item not stored inside Shulker Box", ok, str(root))

        # K: double chest support
        r.reset({0: "minecraft:shulker_box"}, "minecraft:stone 4",
                blocks=[(0, 100, 0, "minecraft:chest"), (1, 100, 0, "minecraft:chest"), (0, 101, 0, "minecraft:hopper[facing=down]")])
        w(0)
        root, slots = r.chest()
        ok = r.check_contents(slots.get(0, {}), {0: ("minecraft:stone", 4)})
        r.record("K: double chest stores items in Shulker Box", ok, str(root))
    except Exception as e:
        print("EXCEPTION", repr(e))
        traceback.print_exc()
    finally:
        passed, total = r.summary()
        out = {"family": family, "results": r.results, "passed": passed, "total": total}
        with open(f"/tmp/shulkerfeeder-testres_{sys.argv[1]}.json", "w") as f:
            json.dump(out, f, indent=1)
        r.close()
    return r

if __name__ == '__main__':
    version = sys.argv[1]
    family = sys.argv[2] if len(sys.argv) > 2 else "modern"
    run(family)
