"""C2 step 3: puts the new paste on the three footprints of the ROUTED board, in place. Plain python, edits only the three footprint blocks of the board's text
(pcbnew's API crashed while doing it). The pads and the strips are symmetric about both axes, so the bottom-side flip changes nothing but the layer. Idempotent.
After writing, it checks that removing all B.Paste items and footprint names from the old and new text leaves the SAME file (nothing else changed)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import pasta_c2  # noqa: E402
import verificacao as V  # noqa: E402

PCB = os.path.join(HERE, "..", "kicad_principal", "slim_principal.kicad_pcb")


def paste_items(blk, hy):
    """spans (inside one footprint block) of the paste-only items of the exposed pad"""
    out = []
    for a, b in pasta_c2.blocks(blk, "(fp_poly"):
        if '"B.Paste"' in blk[a:b]:
            out.append((a, b))
    for a, b in pasta_c2.blocks(blk, '(pad ""'):
        s = blk[a:b]
        if '"B.Paste"' in s and abs(float(re.search(r"\(at (\S+) ([^\s)]+)", s).group(2))) < hy:
            out.append((a, b))
    return sorted(out)


def cut(text, spans):
    for a, b in reversed(spans):
        i = text.rfind("\n", 0, a) + 1
        j = b + 1 if text[b:b + 1] == "\n" else b
        text = text[:i] + text[j:]
    return text


def main():
    T0 = V.inicio()
    old = open(PCB, encoding="utf-8", newline="").read()
    crlf = "\r\n" in old
    old = old.replace("\r\n", "\n")
    t = old
    rest_old, rest_new = {}, {}
    for ref, q in pasta_c2.PARTS.items():
        name, hx, hy, cols, rows, s = q[1], q[2], q[3], q[4], q[5], q[6]
        span = [(a, b) for a, b in pasta_c2.blocks(t, '(footprint "') if '(property "Reference" "%s"' % ref in t[a:b]]
        if len(span) != 1:
            V.falha("%s: %d footprints" % (ref, len(span)))
        a, b = span[0]
        blk = t[a:b]
        if '(layer "B.Cu")' not in blk:
            V.falha(ref + " is not on B.Cu")
        items = paste_items(blk, hy)
        polys = pasta_c2.strips(hx, hy, cols, rows, s)
        new = "".join('\t\t(fp_poly\n\t\t\t(pts %s)\n\t\t\t(stroke\n\t\t\t\t(width 0)\n\t\t\t\t(type solid)\n\t\t\t)\n\t\t\t(fill yes)\n\t\t\t(layer "B.Paste")\n\t\t)\n'
                      % " ".join("(xy %.4f %.4f)" % p for p in pl) for pl in polys)
        nb = cut(blk, items)
        end = nb.rfind("\n", 0, len(nb) - 1) + 1
        nb = nb[:end] + new + nb[end:]
        nb = re.sub(r'^\(footprint "[^"]+"', '(footprint "slim:%s"' % name, nb)
        t = t[:a] + nb + t[b:]
        strip_name = lambda x: re.sub(r'^\(footprint "[^"]+"', "(footprint", x)
        rest_old[ref] = strip_name(cut(blk, items))
        rest_new[ref] = strip_name(cut(nb, paste_items(nb, hy)))
        print("%s -> slim:%s: %d old paste items removed, %d strips added" % (ref, name, len(items), len(polys)))
        if rest_old[ref] != rest_new[ref]:
            V.falha(ref + ": something other than paste changed")
    V.forcar("aplica_pasta_c2")
    open(PCB, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(t)
    print("everything except paste and footprint names is textually identical")
    V.exige([PCB], T0, "aplica_pasta_c2")


if __name__ == "__main__":
    main()
