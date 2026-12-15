"""Recalcula as medidas do artigo a partir de achados_classificados.csv.

Uso:
    python scripts/calcular_medidas.py achados_classificados.csv
    python scripts/calcular_medidas.py achados_classificados.csv --registros

Imprime:
  - apontamentos por execução (Tabela de volume);
  - apontamentos por categoria declarada, rótulos da triagem e motivos dos
    falsos positivos;
  - correspondência por item e por condição (M1), com e sem F4;
  - itens por execução, união e interseção;
  - sensibilidade aos casos de fronteira IA-361 e IA-370 e à inclusão de F4;
  - kappa de Fleiss entre as cinco execuções de cada modelo (diagnóstico de
    repetibilidade dos demais apontamentos), por duas implementações.

Os identificadores IA-NNN são o número da linha de dados no CSV (1 = primeira
linha após o cabeçalho).

Critério de correspondência (Seção "Medidas" do artigo): o intervalo de linhas
do registro deve se sobrepor ao do item e a descrição deve apontar a mesma
causa. A coluna "Corresponde a item do gabarito" traz a triagem automática,
anterior à fixação de F4 e E1 (ver docs/GABARITO_E_REDEFINICOES.md). Este
script parte dela e aplica:
  - F1, F2, F3, D1: item da triagem + sobreposição com as linhas do item;
  - E2: item da triagem + sobreposição + descrição que trata do literal sem
    nome (uma crítica à profundidade fixa sem falar do literal não pontua);
  - E1: sobreposição com 46 ou 155 + descrição da leitura repetida de
    Input.GetAxis em vez de reutilizar directionX (a animação duplicada e a
    comparação de float com 0 não pontuam);
  - F4: sobreposição com 105 + AddForce fora do ciclo físico (FixedUpdate);
    a altura do salto não pontua;
  - IA-370 fica fora de D1 na contagem principal (caso de fronteira); IA-361
    fica fora de F2 por não se sobrepor à linha 116.
As regras por palavra-chave são uma forma reprodutível de registrar essas
decisões sobre os 402 registros; elas reproduzem as tabelas do artigo, mas não
substituem a leitura das descrições.

Script escrito em dezembro de 2026, depois das análises, para permitir que as
tabelas sejam recalculadas a partir dos dados publicados. Licença MIT.
"""
import argparse
import csv
import re

MODELOS = ["Claude", "ChatGPT", "Gemini", "DeepSeek"]
ITENS6 = ["F1", "F2", "F3", "D1", "E1", "E2"]
ITENS7 = ["F1", "F2", "F3", "F4", "D1", "E1", "E2"]
LINHAS = {
    "F1": [(72, 76)],
    "F2": [(116, 116)],
    "F3": [(49, 49)],
    "F4": [(105, 105)],
    "D1": [(155, 155)],
    "E1": [(46, 46), (155, 155)],
    "E2": [(47, 47)],
}
FRONTEIRA = {361: "F2", 370: "D1"}  # IA-NNN -> item que pontuaria na sensibilidade

METODOS = ["Start", "Update", "HandleInput", "GetDirectionX", "Move", "Jump",
           "Attack", "DetectGround", "DetectSlope", "VelocityLimiter",
           "OnCollisionEnter2D", "OnCollisionStay2D"]
GRUPOS = {"F": "Funcional", "D": "Desempenho", "E": "Evolutividade"}
BLOCOS_ARQUIVO = set(METODOS) | {"Campos"}

RE_E2 = re.compile(r"literal|m[aá]gic|sem nome|constante", re.I)
RE_E1 = re.compile(r"novamente|de novo|directionX|redundante|duplic", re.I)
RE_F4 = re.compile(r"FixedUpdate|ciclo f[ií]sico|passo f[ií]sico", re.I)


def sobrepoe(a, b, item):
    return any(a <= hi and b >= lo for lo, hi in LINHAS[item])


def correspondencias(ia, r):
    a, b = int(r["Linha inicial"]), int(r["Linha final"])
    d = r["Descrição"]
    triagem = [x for x in r["Corresponde a item do gabarito"].split(",") if x]
    s = {x for x in triagem if x in ("F1", "F2", "F3", "D1") and sobrepoe(a, b, x)}
    if "E2" in triagem and sobrepoe(a, b, "E2") and RE_E2.search(d):
        s.add("E2")
    if sobrepoe(a, b, "E1") and "GetAxis" in d and RE_E1.search(d):
        s.add("E1")
    if sobrepoe(a, b, "F4") and "AddForce" in d and RE_F4.search(d):
        s.add("F4")
    if ia in FRONTEIRA:
        s.discard(FRONTEIRA[ia])
    return s


def modelo(r):
    return r["Modelo"].split()[0]


def fleiss_binario(contagens, n):
    """Fleiss para duas categorias (marcado / não marcado)."""
    N = len(contagens)
    P = [(s * (s - 1) + (n - s) * (n - s - 1)) / (n * (n - 1)) for s in contagens]
    pbar = sum(P) / N
    p1 = sum(contagens) / (N * n)
    pe = p1 ** 2 + (1 - p1) ** 2
    return (pbar - pe) / (1 - pe)


def fleiss_geral(tabela):
    """Fleiss pela forma geral, com tabela unidades x categorias."""
    N = len(tabela)
    n = sum(tabela[0])
    k = len(tabela[0])
    p = [sum(lin[j] for lin in tabela) / (N * n) for j in range(k)]
    Pi = [(sum(x * x for x in lin) - n) / (n * (n - 1)) for lin in tabela]
    Pbar = sum(Pi) / N
    Pe = sum(x * x for x in p)
    return (Pbar - Pe) / (1 - Pe)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--registros", action="store_true",
                    help="lista os registros que pontuam cada item")
    args = ap.parse_args()

    with open(args.csv, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))

    corr = {ia: correspondencias(ia, r) for ia, r in enumerate(rows, 1)}
    hits = {}  # (modelo, exec) -> {item: [IA]}
    volume = {}
    for ia, r in enumerate(rows, 1):
        chave = (modelo(r), int(r["Execução"]))
        volume[chave] = volume.get(chave, 0) + 1
        for x in corr[ia]:
            hits.setdefault(chave, {}).setdefault(x, []).append(ia)

    def tem(m, e, item, extra=()):
        if item in hits.get((m, e), {}):
            return True
        return any(FRONTEIRA[ia] == item and modelo(rows[ia - 1]) == m
                   and int(rows[ia - 1]["Execução"]) == e for ia in extra)

    print(f"Registros: {len(rows)}\n")

    print("== Apontamentos por execução ==")
    for m in MODELOS:
        v = [volume.get((m, e), 0) for e in range(1, 6)]
        print(f"{m:9s} {v}  total {sum(v)}")

    print("\n== Apontamentos por categoria declarada ==")
    cats = ["F1", "F2", "F3", "F4", "D1", "E1", "E2", "O"]
    for c in cats:
        v = [sum(1 for r in rows if modelo(r) == m and r["Categoria do modelo"] == c)
             for m in MODELOS]
        print(f"{c:4s}" + "".join(f"{x:>10d}" for x in v) + f"{sum(v):>10d}")

    print("\n== Rótulos da triagem automática ==")
    for rot in ["item do gabarito", "válido ou discutível", "falso positivo"]:
        v = [sum(1 for r in rows if modelo(r) == m
                 and r["Avaliação (proposta do operador)"] == rot) for m in MODELOS]
        print(f"{rot:22s}" + "".join(f"{x:>6d}" for x in v))

    print("\n== Motivos anotados nos falsos positivos da triagem ==")
    motivos = {}
    for r in rows:
        if r["Avaliação (proposta do operador)"] == "falso positivo":
            k = r["Detalhe"]
            motivos.setdefault(k, {m: 0 for m in MODELOS})[modelo(r)] += 1
    for k, v in sorted(motivos.items(), key=lambda kv: -sum(kv[1].values())):
        print(f"{k[:60]:60s}" + "".join(f"{v[m]:>4d}" for m in MODELOS))

    print("\n== Correspondência por item (pares item-execução) ==")
    print("ID  " + "".join(f"{m:>10s}" for m in MODELOS))
    for it in ITENS6 + ["F4"]:
        print(f"{it:4s}" + "".join(
            f"{sum(tem(m, e, it) for e in range(1, 6)):>8d}/5" for m in MODELOS))
    tot = {m: sum(tem(m, e, it) for e in range(1, 6) for it in ITENS6) for m in MODELOS}
    print("Total seis itens: " + ", ".join(
        f"{m} {tot[m]}/30 ({100 * tot[m] / 30:.1f}%)" for m in MODELOS))

    print("\n== Itens por execução (ordem F1 F2 F3 D1 E1 E2) ==")
    for m in MODELOS:
        seqs = []
        for e in range(1, 6):
            bits = "".join("1" if tem(m, e, it) else "0" for it in ITENS6)
            seqs.append(bits)
            print(f"{m:9s} {e}  {volume.get((m, e), 0):3d}  {bits}  {bits.count('1')}/6")
        uniao = [it for k, it in enumerate(ITENS6) if any(s[k] == "1" for s in seqs)]
        inter = [it for k, it in enumerate(ITENS6) if all(s[k] == "1" for s in seqs)]
        print(f"{'':9s} união {len(uniao)}/6; em todas: {', '.join(inter) or '-'}")

    print("\n== Sensibilidade ==")
    cenarios = [("Seis itens (principal)", ITENS6, ()),
                ("+ IA-361 em F2", ITENS6, (361,)),
                ("+ IA-370 em D1", ITENS6, (370,)),
                ("+ ambos", ITENS6, (361, 370)),
                ("Sete itens, com F4", ITENS7, ())]
    for nome, itens, extra in cenarios:
        den = 5 * len(itens)
        vals = [sum(tem(m, e, it, extra) for e in range(1, 6) for it in itens)
                for m in MODELOS]
        print(f"{nome:24s} " + "  ".join(f"{v}/{den}" for v in vals))

    print("\n== Kappa de Fleiss entre execuções (36 unidades: 12 métodos x 3 grupos) ==")
    marcas = {}
    for ia, r in enumerate(rows, 1):
        if corr[ia]:
            continue  # registros correspondentes ao gabarito, incluindo F4
        if r["Avaliação (proposta do operador)"] == "falso positivo":
            continue
        cat = r["Categoria do modelo"]
        if cat == "O":
            continue
        blocos = set(r["Blocos"].split(";"))
        if blocos >= BLOCOS_ARQUIVO:
            continue  # registro sobre o arquivo inteiro, fora de qualquer método
        for b in blocos & set(METODOS):
            marcas.setdefault((modelo(r), int(r["Execução"])), set()).add((b, GRUPOS[cat[0]]))
    unidades = [(b, g) for b in METODOS for g in GRUPOS.values()]
    for m in MODELOS:
        cont = [sum(u in marcas.get((m, e), set()) for e in range(1, 6)) for u in unidades]
        k1 = fleiss_binario(cont, 5)
        k2 = fleiss_geral([[c, 5 - c] for c in cont])
        por_exec = [len(marcas.get((m, e), ())) for e in range(1, 6)]
        print(f"{m:9s} unidades por execução {por_exec}  kappa {k1:.3f} (conferência {k2:.3f})")

    if args.registros:
        print("\n== Registros que pontuam cada item ==")
        for m in MODELOS:
            for e in range(1, 6):
                h = hits.get((m, e), {})
                txt = "; ".join(f"{it}: " + ", ".join(f"IA-{ia:03d}" for ia in h[it])
                                for it in ITENS7 if it in h)
                print(f"{m:9s} {e}  {txt}")


if __name__ == "__main__":
    main()
