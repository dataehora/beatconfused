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
    "C470375": ("fornecido pelo J", "alps_SRBV170501/3D/SRBV170501.stp (biblioteca SamacSys, 7 dez 2026); a aba é a trava anti-giro do desenho da Alps. ATENÇÃO: o footprint da placa tem os terminais 6..10 espelhados (ELETRONICA.md C2)"),
    "C7496631": ("fornecido pelo J", "wurth_9774025151R/3D/9774025151R.stp (biblioteca SamacSys, 7 dez 2026)"),
}
PASSIVE_KICAD = ("C_0402", "C_0603", "C_0805", "R_0402")

# (grupo, refs, qtd, peça, fabricante/PN, situação, modelo, especificação, o que falta / sites tentados)
MEC = [
    ("principal", "J101 (módulo)", 1, "MicroMod Teensy Processor", "SparkFun DEV-16402", "fornecido pelo J", "student/eTutti_3D.3dshapes/SparkFun MicroMod Teensy Processor.step (cartão com as peças)",
     "https://www.sparkfun.com/sparkfun-micromod-teensy-processor.html ; https://learn.sparkfun.com/tutorials/micromod-teensy-processor-hookup-guide/all ; https://github.com/sparkfun/MicroMod_Teensy_Processor", ""),
    ("principal", "RV401", 1, "Potenciômetro de volume com clique", "Alps Alpine RK117111400C", "aproximação", "sólidos construídos em case/cena_principal.py (corpo 13 x 11,7 x 6,5, bucha, eixo)",
     "fornecimento/datasheets/alps/Alps_RK117_catalogo_p28-31.pdf", "STEP: tech.alpsalpine.com pede aceite de termos; sem código LCSC/EasyEDA"),
    ("principal", "J202 (bateria)", 1, "Bateria LiPo 1S 1000 mAh com PCM", "Cellevia LP803040 (= Akyga AKY0571)", "construído (exceção aprovada R42SL)", "construidos/bateria_LP803040.step (do desenho cotado da folha: 42,5 x 31,0 x 8,5)",
     "https://ormix.lv/en/product/35361 (folha em fornecimento/datasheets/baixados/bat_LP803040_ormix.pdf)", ""),
    ("régua", "SW1-SW8 (x4)", 32, "Switch magnético baixo (com o ímã)", "Gateron KS-33D", "baixado", "fornecimento/gateron/KS-33D_FB_POM_Mini.stp", "fornecimento/gateron/SPEC-KS-33D-001_KS-33DD10B060NW-D276.pdf", ""),
    ("montagem", "cabo FFC", 4, "Cabo FFC 8 vias 0,5 mm x 20 mm", "sem PN de catálogo com 20 mm", "aproximação", "fita desenhada em case/montagem.py", "não há", "o mais curto achado: Parlex 050R8-51B (50,8 mm), não cabe; pergunta ao J"),
    ("montagem", "M2 da régua", 8, "Parafuso M2 x 6 pan + porca M2", "Accu SPP-M2-6-A2 + HPN-M2-A2", "aproximação", "sólidos por medidas padrão (case/cena_regua.py)", "https://www.accu.co.uk/pozi-pan-head-screws/9242-SPP-M2-6-A2 ; https://www.accu.co.uk/hexagon-nuts/7884-HPN-M2-A2", "STEP pede conta com e-mail confirmado na Accu: o J baixa"),
    ("montagem", "espaçador da régua", 8, "Espaçador D3,8 / D2,2 x 1,3", "sem PN de catálogo", "aproximação", "anel (case/cena_regua.py)", "não há", "nenhum de catálogo com essa medida achado; pergunta ao J (imprimir junto do case)"),
    ("montagem", "M2 do case", 6, "M2 autoatarraxante escareado (5 x 8 mm, 1 x 14 mm)", "sem PN autoatarraxante achado (máquina: Accu SIK-M2-8-A2)", "aproximação", "cilindro + cone (case/montagem.py)", "https://www.accu.co.uk/phillips-countersunk-screws/65899-SIK-M2-8-A2", "pergunta ao J"),
    ("montagem", "M2 da placa", 4, "Parafuso M2 x 5 pan (por cima, no pilar)", "Accu SPP-M2-5-A2 (a confirmar)", "faltando", "não desenhado como peça própria", "não há", "STEP pede conta na Accu: o J baixa"),
    ("montagem", "M2,5 do módulo", 1, "Parafuso M2,5 x 3 escareado", "Accu SSK-M2.5-3-A2 (a confirmar)", "aproximação", "cilindro (case/cena_principal.py)", "não há", "STEP pede conta na Accu: o J baixa"),
    ("montagem", "pés", 16, "Pé autocolante D8: 15 de 1,5 mm e 1 de 1,0 mm", "mais próximo: 3M Bumpon SJ5402 (D7,9 x 2,2)", "aproximação", "case/out/pes.stl (cilindros)", "https://www.3m.com/3M/en_US/p/dc/v000093481/", "0,7 mm mais alto; sem STEP público achado; pergunta ao J"),
    ("montagem", "fios da bateria", 2, "Fios da própria bateria", "da bateria", "aproximação", "tubos em case/fios_a12.py", "folha da bateria", ""),
    ("montagem", "luz do LED", 1, "Guia de luz D2,9 x ~14,6", "candidatos Bivar PLP2 / Dialight 515 (comprimento a confirmar)", "aproximação", "case/out/luz_led.step (cilindro)", "não há", "STEP não obtido; pergunta ao J"),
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
        return st, "modelos/" + note.split(" ")[0], note.split(" ", 1)[1]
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
    head = ["# eTutti Slim · Inventário de modelos 3D e especificações (SPEC R43SL, sessão C2)", "",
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
