"""eTutti Slim (B4, step 1, SPEC R41SL): writes modelos/INVENTARIO.md from the BOMs, the files on disk and the table of mechanical parts below.

    python etutti/hardware/slim/modelos/inventario.py

Fails if an LCSC part of a BOM has neither a downloaded model nor a line saying why (so a new part cannot slip in unlisted).
"""
import csv
import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
BX = os.path.join(HERE, "baixados")
SPECS = json.load(open(os.path.join(SL, "fornecimento", "specs_b4.json"), encoding="utf-8"))
DS = os.path.join(SL, "fornecimento", "datasheets", "baixados")
EASY = "EasyEDA (pelo código LCSC)"
KICAD = "biblioteca 3D do KiCad 10"
# LCSC parts whose model is not the maker's/EasyEDA's exact one
NOTA = {
    "C470375": ("aproximação", "STEP do EasyEDA é o da SRBV141404 (4 posições, mesmo corpo); tem uma aba que a folha da Alps não mostra"),
    "C7496631": ("faltando", "EasyEDA não tem modelo; we-online.com recusa o download direto (403) e a busca do site não achou; na cena é um cilindro D4,2 x 2,5"),
}
PASSIVE_KICAD = ("C_0402", "C_0603", "C_0805", "R_0402")

# (grupo, refs, qtd, peça, fabricante/PN, situação, modelo, especificação, o que falta / sites tentados)
MEC = [
    ("principal", "J101 (módulo)", 1, "MicroMod Teensy Processor", "SparkFun DEV-16402", "fornecido pelo J", "student/eTutti_3D.3dshapes/SparkFun MicroMod Teensy Processor.step (cartão com as peças)",
     "https://www.sparkfun.com/sparkfun-micromod-teensy-processor.html ; https://learn.sparkfun.com/tutorials/micromod-teensy-processor-hookup-guide/all ; https://github.com/sparkfun/MicroMod_Teensy_Processor", ""),
    ("principal", "RV401", 1, "Potenciômetro de volume com clique", "Alps Alpine RK117111400C", "aproximação", "sólidos construídos em case/cena_principal.py (corpo 13 x 11,7 x 6,5, bucha, eixo)",
     "fornecimento/datasheets/alps/Alps_RK117_catalogo_p28-31.pdf", "STEP: tech.alpsalpine.com pede aceite de termos; sem código LCSC/EasyEDA"),
    ("principal", "J202 (bateria)", 1, "Bateria LiPo 1S 1000 mAh com PCM", "Cellevia LP803040 (= Akyga AKY0571)", "faltando", "na cena é uma caixa 31,0 x 42,5 x 8,5",
     "https://ormix.lv/en/product/35361 (folha em fornecimento/datasheets/baixados/bat_LP803040_ormix.pdf)", "STEP: não publicado em ormix.lv, tme.eu, akyga.com"),
    ("régua", "SW1-SW8 (x4)", 32, "Switch magnético baixo (com o ímã)", "Gateron KS-33D", "baixado", "fornecimento/gateron/KS-33D_FB_POM_Mini.stp", "fornecimento/gateron/SPEC-KS-33D-001_KS-33DD10B060NW-D276.pdf", ""),
    ("montagem", "cabo FFC", 4, "Cabo FFC 8 vias 0,5 mm x 20 mm", "sem PN (sob medida)", "aproximação", "fita desenhada em case/montagem.py", "não há", "falta fornecedor/PN; o raio mínimo 3,0 mm é estimado"),
    ("montagem", "M2 da régua", 8, "Parafuso M2 + porca M2 + espaçador", "sem PN", "aproximação", "sólidos por medidas padrão (case/cena_regua.py)", "norma ISO (sem folha de peça)", "falta escolher PN (parafuso, porca, espaçador)"),
    ("montagem", "M2 do case", 6, "M2 autoatarraxante escareado (5 x 8 mm, 1 x 14 mm)", "sem PN", "aproximação", "cilindro + cone (case/montagem.py)", "não há", "falta PN"),
    ("montagem", "M2 da placa", 3, "Parafuso M2 da placa principal", "sem PN", "faltando", "não desenhado como peça própria", "não há", "falta PN e comprimento conferido"),
    ("montagem", "M2,5 do módulo", 1, "Parafuso M2,5 x 3 cabeça chata", "sem PN", "aproximação", "cilindro (case/cena_principal.py)", "não há", "falta PN"),
    ("montagem", "pés", 16, "Pé autocolante de silicone D8: 15 de 1,5 mm e 1 de 1,0 mm (sob o módulo)", "sem PN", "aproximação", "case/out/pes.stl (cilindros)", "não há", "falta PN e dureza"),
    ("montagem", "fios da bateria", 2, "Fios da própria bateria", "da bateria", "aproximação", "tubos em case/fios_a12.py", "folha da bateria", ""),
    ("montagem", "luz do LED", 1, "Guia de luz D2,9", "sem PN (nosso desenho)", "aproximação", "case/out/luz_led.step (cilindro)", "não há", "decidir: peça comprada (PN) ou impressa"),
    ("próprio", "case", 2, "Casca e bandeja", "desenho nosso", "próprio", "case/case.py -> case/out/{tampo,base}.step", "SPEC + RESTRICOES_CASE.md", ""),
    ("próprio", "botões", 32, "Cabeça de botão", "desenho nosso", "próprio", "estudos/botao/botao.py", "SPEC", ""),
    ("próprio", "knobs", 2, "Knobs de volume e registros", "desenho nosso", "próprio", "case/knob_a9.py", "SPEC", ""),
    ("próprio", "placas", 9, "Placa principal, 4 réguas, 4 grades", "desenho nosso", "próprio", "pcb/kicad_principal, pcb/kicad_regua", "SPEC", ""),
]


def lcsc_rows():
    rows = {}
    for f, board, mult in (("bom_esquema.csv", "principal", 1), ("bom_regua.csv", "régua", 4)):
        for r in csv.DictReader(open(os.path.join(SL, "pcb", f), encoding="utf-8")):
            c = r["lcsc"]
            if not c.startswith("C"):
                continue
            q = rows.setdefault(c, {"refs": [], "n": 0, "boards": [], "val": r.get("valor_peca") or r.get("valor"), "fp": r.get("encapsulamento", "")})
            refs = r["referencias"].split()
            q["refs"].append(("" if board == "principal" else "régua:") + ("%s..%s" % (refs[0], refs[-1]) if len(refs) > 4 else " ".join(refs)))
            q["n"] += len(refs) * mult
            if board not in q["boards"]:
                q["boards"].append(board)
            q["fp"] = q["fp"] or r.get("encapsulamento", "")
    return rows


def model_of(c, q):
    hit = sorted(glob.glob(os.path.join(BX, "*_%s.step" % c)))
    if c in NOTA:
        st, note = NOTA[c]
        return st, (("modelos/baixados/" + os.path.basename(hit[0])) if hit else "não há"), note
    if hit:
        return "baixado", "modelos/baixados/%s (%s)" % (os.path.basename(hit[0]), EASY), ""
    if q["fp"].startswith(PASSIVE_KICAD):
        return "baixado", "%s (%s)" % (KICAD, q["fp"]), ""
    return None, None, None


def main():
    t = time.strftime("%Y-%m-%d %H:%M")
    out, faltam, aprox, count, nspec, bad = [], [], [], {}, 0, []
    out.append("| Placa | Referências | Qtd | Peça (fabricante PN, LCSC) | Situação | Modelo 3D | Especificação |")
    out.append("|---|---|---|---|---|---|---|")
    total = 0
    for c, q in sorted(lcsc_rows().items(), key=lambda kv: (kv[1]["boards"][0], kv[1]["refs"][0])):
        st, mod, note = model_of(c, q)
        if st is None:
            bad.append(c)
            continue
        s = SPECS.get(c, {})
        pdf = os.path.join(DS, c + ".pdf")
        has = os.path.exists(pdf)
        spec = ("%s ; cópia local %s.pdf" % (s.get("pagina", ""), c)) if has else s.get("pagina", "")
        if c == "C22401868":
            spec = "https://www.ti.com/lit/ds/symlink/tmag5253.pdf ; cópia local %s.pdf" % c
        if c == "C2651833":
            spec = "https://www.pjrc.com/teensy/SGTL5000.pdf (folha da NXP) ; cópia local %s.pdf" % c
        if not has:
            bad.append(c + " (sem folha)")
        nspec += has
        name = "%s %s (%s)" % (s.get("fabricante", "?"), s.get("pn", q["val"]), c)
        out.append("| %s | %s | %d | %s | %s | %s%s | %s |" % ("+".join(q["boards"]), ", ".join(q["refs"]), q["n"], name, st, mod, (": " + note) if note else "", spec))
        count[st] = count.get(st, 0) + 1
        total += 1
        if st == "faltando":
            faltam.append((name, note))
        if st == "aproximação":
            aprox.append((name, note))
    for g, refs, n, peca, pn, st, mod, spec, note in MEC:
        out.append("| %s | %s | %d | %s (%s) | %s | %s | %s%s |" % (g, refs, n, peca, pn, st, mod, spec, (" ; falta: " + note) if note and st != "próprio" else ""))
        count[st] = count.get(st, 0) + 1
        total += 1
        nspec += not (spec.startswith("não há") or spec.startswith("norma"))
        if st == "faltando":
            faltam.append(("%s (%s)" % (peca, pn), note))
        if st == "aproximação":
            aprox.append(("%s (%s)" % (peca, pn), note or mod))
    if bad:
        print("FALHA: peças sem modelo/folha e sem justificativa:", bad)
        return 1
    head = ["# eTutti Slim · Inventário de modelos 3D e especificações (SPEC R41SL)", "",
            "Gerado por `modelos/inventario.py` em %s. Não editar à mão." % t, "",
            "**%d itens** (tipos de peça). Modelo 3D: %s. Com especificação: %d." % (total, ", ".join("%s %d" % (k, v) for k, v in sorted(count.items())), nspec), "",
            "Os STEP do EasyEDA e as folhas dos fabricantes ficam locais (`modelos/baixados/`, `fornecimento/datasheets/baixados/`, fora do Git: o repositório é público); o link exato está na tabela e em `fornecimento/specs_b4.json`.",
            "Furos, pads de solda (J202) e pontos de teste não são peças.", "", "## Faltando (o J busca)", ""]
    head += ["- **%s**: %s" % f for f in faltam] + ["", "## Aproximações que aguardam decisão do J", ""] + ["- **%s**: %s" % a for a in aprox] + ["", "## Todas as peças", ""]
    p = os.path.join(HERE, "INVENTARIO.md")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(head + out) + "\n")
    print("itens %d | %s | com especificacao %d | faltando %d | aproximacoes %d" % (total, count, nspec, len(faltam), len(aprox)))
    print("VERIFICADO %s" % p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
