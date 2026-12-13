"""eTutti Slim C3: the JLCPCB package of the main board (MicroMod version) -> fab/principal_micromod/. KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/fab/gera_c3.py

Reads pcb/kicad_principal (the routed official board, never written). Copy for fabrication: silkscreen fixes (C1's functions), zones refilled, DRC with parity; then
Gerbers + Excellon zip, BOM (bottom side, JLCPCB parts only), CPL by each code's EasyEDA footprint (Student V01 method), home-parts list, mask / paste checks.
Nothing is bought, quoted or ordered.
"""
import csv
import json
import math
import os
import re
import shutil
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path[:0] = [HERE, SLIM, os.path.join(SLIM, "fornecimento")]
import verificacao as V  # noqa: E402
import c1_prepara as P  # noqa: E402
import gera_fab as G  # noqa: E402
import cpl_jlc_slim as Q  # noqa: E402

NAME = "principal_micromod"
OUT = os.path.join(HERE, NAME)
SRC = os.path.join(SLIM, "pcb", "kicad_principal")
KD = os.path.join(OUT, "kicad")
PCB = os.path.join(KD, "slim_principal.kicad_pcb")
P.VERSION = "v0.3 C8  2026-12"
mm = pcbnew.ToMM
BOM = list(csv.DictReader(open(os.path.join(SLIM, "pcb", "bom_esquema.csv"), encoding="utf-8")))
HOME = {r for row in BOM if row["montagem"].startswith("casa") for r in row["referencias"].split()}
HOWTO = {
    "H101": "face de BAIXO. Antes do módulo e das peças de cima. Ferro 350 °C com fluxo (o aço e o plano de GND puxam calor: contar alguns segundos); flange assentado plano, solda também pelo anel na face de cima (na placa de 1,6 mm o ressalto termina 0,2 mm abaixo dessa face: encher o furo com solda). Passo a passo: fornecimento/EM_CASA.md.",
    "J202": "face de CIMA (furo passante, 2 pinos). JST PH B2B-PH-K-S: corpo encostado na placa, rasgo/chave como no desenho da serigrafia; pino 1 = + (marca +, lado ESQUERDO visto de cima, com o USB para tras). No cabo: cortar o plugue SYR-02T da bateria UM FIO DE CADA VEZ e emendar (solda + termoencolhivel, emendas desencontradas) no rabicho PHR-2 AWG26 (Adafruit 261). COMPRIMENTOS (do modelo): deixar ~18 mm de fio na bateria; no rabicho, contando do plugue, ~48 mm no + e ~45 mm no - (ja com ~5 mm de emenda). ANTES de encaixar: medir com multimetro o contato do plugue que entra no pino marcado + na placa (esquerdo, visto de cima, com o USB para tras): ele tem de ser o + da bateria. NAO confiar na cor do fio (se vier invertido, trocar os terminais de lugar na carcaca).",
    "J301": "face de CIMA (furo passante). Pinos 2 e 5 (luva) ja ligados na placa (R45SL): nenhuma ponte em casa. Encostar o corpo na placa, boca para a parede do case; soldar um pino, conferir o alinhamento, soldar o resto. Os pinos têm 2,8 mm (desenho XKB A1) e sobram cerca de 1,2 mm abaixo da placa de 1,6: soldar por baixo; o piso fica longe.",
    "SW401": "face de CIMA (furo passante). Os 10 terminais + 2 MP, corpo assentado nos quatro pés (a aba do lado do eixo não entra em furo nenhum). Eixo cortado em casa (ponta z 31,25 = 23,25 mm acima da placa).",
    "RV401": "face de CIMA (furo passante). Bourns PRS11R-415F-S103B1: 3 terminais, 2 da chave, 2 abas. Corpo encostado na placa. Eixo NAO se corta. PASSO CONDICIONADO AO OK DO J: cortar os terminais da chave a no maximo 0,7 mm sob a placa (margem de tolerancia do cabo FFC da fileira 4). Ver fornecimento/EM_CASA.md.",
    "D401": "face de CIMA (furo passante). LED 3 mm XL-B324SURSYGW dobrado 90 graus, apontando para a parede ESQUERDA, eixo z 10,5, frente rente a parede; pino 1 (ponto + G, lado da frente do instrumento) = catodo verde, meio = anodo, pino 2 = catodo vermelho. Passo a passo: fornecimento/EM_CASA.md.",
}


def copy_project():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(KD, exist_ok=True)
    for f in os.listdir(SRC):
        p = os.path.join(SRC, f)
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(KD, f), dirs_exist_ok=True)
        elif not f.endswith(".kicad_prl"):
            shutil.copy2(p, os.path.join(KD, f))
    pro = os.path.join(KD, "slim_principal.kicad_pro")
    d = json.load(open(pro, encoding="utf-8"))
    d["board"]["design_settings"].setdefault("rule_severities", {})["silk_edge_clearance"] = "warning"
    json.dump(d, open(pro, "w", encoding="utf-8"), indent=2)
    return pro


def copper(b):
    return sorted((t.GetNetname(), t.Type(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) for t in b.GetTracks())


def prepare():
    pro = copy_project()
    shutil.copy2(pro, pro + ".bak")
    b = pcbnew.LoadBoard(PCB)
    before = copper(b)
    big, gone = P.silk_fixes(b)
    shown, hidden, titles = P.silk(b, "principal")
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(PCB, b)
    for loop in range(6):
        shutil.copy2(pro + ".bak", pro)
        r = P.drc(PCB, os.path.join(OUT, "drc_principal_fab.json"))
        b = pcbnew.LoadBoard(PCB)
        if not P.clipped(b, r.get("violations", [])):
            break
        pcbnew.SaveBoard(PCB, b)
    shutil.move(pro + ".bak", pro)
    r = P.drc(PCB, os.path.join(OUT, "drc_principal_fab.json"))
    res = {"violacoes": len(r.get("violations", [])), "abertas": len(r.get("unconnected_items", [])), "paridade": len(r.get("schematic_parity", []))}
    same = copper(pcbnew.LoadBoard(PCB)) == before
    print("serigrafia: %d textos ajustados, %d refs mostradas, %d escondidas, titulos %s | DRC %s | cobre igual a placa oficial: %s" % (big, shown, len(hidden), titles, res, same))
    for v in r.get("violations", [])[:10]:
        print("   ", v["type"], v["description"], [i["description"] for i in v["items"]])
    if any(res.values()) or not same:
        V.falha("placa de fabricacao nao fecha")
    json.dump(dict(res, cobre_igual=same, refs_escondidas=hidden), open(os.path.join(OUT, "preparo.json"), "w"), indent=1)


def bom():
    b = pcbnew.LoadBoard(PCB)
    lines, home, nocode = {}, {}, []
    key = lambda f: (re.sub(r"\d", "", f.GetReference()), int(re.sub(r"\D", "", f.GetReference()) or 0))
    for f in sorted(b.GetFootprints(), key=key):
        r, code = f.GetReference(), f.GetFieldText("LCSC") if f.HasField("LCSC") else ""
        if r in HOME:
            home[r] = (f.GetValue(), code if code != "-" else "", "baixo" if f.IsFlipped() else "cima")
            continue
        if f.IsExcludedFromBOM() or f.IsDNP():
            continue
        if not f.IsFlipped() or code in ("", "-"):
            nocode.append((r, f.GetValue(), code, f.IsFlipped()))
            continue
        lines.setdefault((f.GetValue(), str(f.GetFPID().GetLibItemName()), code), []).append(r)
    print("fora da BOM e fora da lista de casa:", nocode)
    with open(os.path.join(OUT, "slim_principal_micromod_bom.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (val, fp, code), refs in lines.items():
            w.writerow([val, ",".join(refs), fp, code])
    with open(os.path.join(OUT, "em_casa.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ref", "peca", "LCSC", "face", "como soldar"])
        for r in ["H101", "SW401", "RV401", "J301", "D401", "J202"]:
            val, code, face = home[r]
            w.writerow([r, val, code, face, HOWTO[r]])
    if set(home) != set(HOWTO):
        V.falha("lista de casa mudou: %s" % sorted(home))
    print("BOM: %d linhas, %d pecas; em casa: %s" % (len(lines), sum(map(len, lines.values())), sorted(home)))


def masks():
    b = pcbnew.LoadBoard(PCB)
    d = os.path.join(OUT, "gerbers")
    pts, regions = G.flashes(os.path.join(d, next(f for f in os.listdir(d) if "F_Mask" in f)))
    vias = [(mm(t.GetPosition().x), -mm(t.GetPosition().y)) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    open_ = [v for v in vias if any(math.dist(v, p) < 0.2 for p in pts) or any(r[0] <= v[0] <= r[2] and r[1] <= v[1] <= r[3] for r in regions)]
    t = {"vias": len(vias), "vias_com_abertura_F_Mask": len(open_), "camadas_gerber": sorted(os.listdir(d))}
    json.dump(t, open(os.path.join(OUT, "tampamento.json"), "w"), indent=1)
    print("vias %d, com abertura na mascara da frente %d" % (len(vias), len(open_)))
    if open_:
        V.falha("via com mascara aberta na frente")


def cpl():
    Q.BOARDS = {NAME: PCB}
    real = Q.parts
    Q.parts = lambda board: (t for t in real(board) if t[1] not in HOME)
    if Q.cpl():
        V.falha("CPL sem footprint para algum codigo")


def main():
    T0 = V.inicio()
    prepare()
    z, n = G.gerbers.__call__(NAME, PCB)
    print("%d arquivos de fabricacao -> %s" % (n, os.path.basename(z)))
    masks()
    bom()
    cpl()
    files = [z] + [os.path.join(OUT, f) for f in ("slim_principal_micromod_bom.csv", "slim_principal_micromod_cpl.csv", "em_casa.csv", "drc_principal_fab.json")]
    V.forcar("gera_c3")
    V.exige(files, T0, "gera_c3")


if __name__ == "__main__":
    main()
