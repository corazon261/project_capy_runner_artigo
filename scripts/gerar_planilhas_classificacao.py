import csv, sys, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

src = sys.argv[1]
rows = list(csv.DictReader(open(src, encoding='utf-8-sig'), delimiter=';'))
recs = []
for i, r in enumerate(rows, 1):
    if not r['Modelo']: continue
    recs.append(dict(id=f"IA-{i:03d}", modelo=r['Modelo'], run=int(r['Execução']),
        a=int(r['Linha inicial']), b=int(r['Linha final']), cat=r['Categoria'], txt=r['Descrição']))
short = lambda m: m.split()[0]
cnt = collections.Counter((short(r['modelo']), r['run']) for r in recs)
print(sorted(cnt.items()))

ITENS = [
 ("F1","Ataque permitido com interface aberta",[(72,76)]),
 ("F2","Ausência de checagem do componente antes de Damage",[(116,116)]),
 ("F3","Atualização de movimento físico em Update",[(49,49)]),
 ("F4","AddForce com impulso fora de FixedUpdate (só sensibilidade)",[(105,105)]),
 ("D1","Reatribuição incondicional de material físico a cada frame",[(155,155)]),
 ("E1","Leitura duplicada de Input.GetAxis em vez de reutilizar directionX",[(46,46),(155,155)]),
 ("E2","Literal sem nome (-5) no eixo Z",[(47,47)]),
]
# Proposta atual do artigo (Tabela por execução, ordem F1 F2 F3 F4 D1 E1 E2)
PROP = {"Claude":["1110011","1110011","1110111","1110011","1110111"],
        "ChatGPT":["1110001","0110000","0110100","0110010","1110010"],
        "Gemini":["0100001"]*5,
        "DeepSeek":["1110011","1110110","1110100","1011011","1111010"]}
ORDER = ["Claude","ChatGPT","Gemini","DeepSeek"]
ov = lambda r, rng: any(r['a'] <= hi and r['b'] >= lo for lo, hi in rng)

pairs = []
for m in ORDER:
    for run in range(1,6):
        for k,(iid,desc,rng) in enumerate(ITENS):
            cands = [r for r in recs if short(r['modelo'])==m and r['run']==run and ov(r,rng)]
            pairs.append(dict(m=m, run=run, iid=iid, desc=desc,
                lin=", ".join(f"{lo}" if lo==hi else f"{lo}–{hi}" for lo,hi in rng),
                cands=cands, prop=int(PROP[m][run-1][k])))
# As listas das equipes humanas se perderam; só os pares de IA entram.
print(len(pairs), "pares")

F = "Arial"; thin = Side(style="thin", color="BBBBBB")
B = Border(left=thin,right=thin,top=thin,bottom=thin)
HEAD = PatternFill("solid", fgColor="1F3864"); YEL = PatternFill("solid", fgColor="FFFF00")
GREY = PatternFill("solid", fgColor="F2F2F2")
wrap = Alignment(wrap_text=True, vertical="top")

def instr(ws, avaliador):
    ws.title = "Instruções"
    lines = [
     (f"Classificação independente — Avaliador {avaliador}", True),
     ("", False),
     ("O que fazer", True),
     ("1. Na aba 'Pares', preencha SOMENTE as células amarelas: coluna 'Decisão' (1 = a execução aponta o item; 0 = não aponta) e, se for 1, o ID do registro que justifica.", False),
     ("2. Regra: o registro precisa (a) sobrepor as linhas do item e (b) descrever a MESMA CAUSA. Mesma linha com outra causa = 0. Mesma categoria com outro problema = 0.", False),
     ("3. Uma execução pontua no máximo uma vez por item, mesmo com vários registros correspondentes.", False),
     ("4. Não converse com o outro avaliador nem consulte a planilha dele até os dois terminarem. Não consulte a proposta do artigo.", False),
     ("5. A coluna 'Registros candidatos' lista todos os registros daquela execução cujas linhas sobrepõem o item. Registros sem sobreposição não pontuam pela regra.", False),
     ("", False),
     ("Exemplo de preenchimento (fictício, não está na aba Pares)", True),
     ("Par 999 | Claude | Execução 9 | E1 | candidatos: IA-900 (155–155) 'GetAxis é lido de novo em vez de usar directionX' → Decisão = 1 | Registro = IA-900 | Observação: mesma causa", False),
     ("Par 998 | Claude | Execução 9 | E1 | candidatos: IA-901 (74–74) 'AttackAnimation chamada duas vezes' → Decisão = 0 | Registro = (vazio) | Observação: outra causa (animação, não eixo)", False),
     ("", False),
     ("Itens de referência", True)]
    for t,bold in lines:
        ws.append([t]); c = ws.cell(ws.max_row,1); c.font = Font(name=F, bold=bold, size=12 if bold else 10); c.alignment = wrap
    ws.append(["ID","Item","Linhas"])
    for c in ws[ws.max_row]: c.font = Font(name=F,bold=True)
    for iid,desc,rng in ITENS:
        ws.append([iid,desc,", ".join(f"{lo}" if lo==hi else f"{lo}–{hi}" for lo,hi in rng)])
        for c in ws[ws.max_row]: c.font = Font(name=F,size=10)
    ws.column_dimensions['A'].width = 110; ws.column_dimensions['B'].width = 60

def pares(ws, with_prop=False):
    hdr = ["Par","Modelo","Execução","Item","Linhas do item","Item (descrição)","Registros candidatos (ID, linhas, categoria declarada, texto)","Decisão (1/0)","Registro que justifica","Observação"]
    ws.append(hdr)
    for c in ws[1]:
        c.font = Font(name=F,bold=True,color="FFFFFF"); c.fill = HEAD; c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = B
    for n,p in enumerate(pairs,1):
        ct = "\n".join(f"{r['id']} ({r['a']}–{r['b']}, {r['cat']}): {r['txt']}" for r in p['cands']) or "— nenhum registro sobrepõe as linhas do item —"
        ws.append([n,p['m'],p['run'],p['iid'],p['lin'],p['desc'],ct,None,None,None])
        for c in ws[ws.max_row]:
            c.font = Font(name=F,size=9); c.alignment = wrap; c.border = B
        for col in "HI":
            ws[f"{col}{ws.max_row}"].fill = YEL
        if p['iid']=="F4":
            for col in "ABCDEFG": ws[f"{col}{ws.max_row}"].fill = GREY
    widths = dict(A=5,B=9,C=8,D=5,E=9,F=30,G=90,H=10,I=14,J=28)
    for k,v in widths.items(): ws.column_dimensions[k].width = v
    ws.freeze_panes = "H2"
    dv = DataValidation(type="list", formula1='"0,1"', allow_blank=True); ws.add_data_validation(dv)
    dv.add(f"H2:H{len(pairs)+1}")
    ws.auto_filter.ref = f"A1:J{len(pairs)+1}"

for av in "AB":
    wb = Workbook(); instr(wb.active, av); pares(wb.create_sheet("Pares"))
    wb.save(f"classificacao_avaliador_{av}.xlsx")

# Consolidação
wb = Workbook(); ws = wb.active; ws.title = "Consolidação"
ws.append(["Cole na coluna F a coluna 'Decisão' do Avaliador A e na coluna G a do Avaliador B (mesma ordem de pares). A coluna E é a proposta atual do artigo (não mostrar aos avaliadores). Células amarelas = colar."])
ws["A1"].font = Font(name=F,bold=True); ws["A1"].alignment = wrap; ws.merge_cells("A1:I1"); ws.row_dimensions[1].height = 32
hdr = ["Par","Modelo","Execução","Item","Proposta do artigo","Avaliador A","Avaliador B","A = B?","Consenso (preencher se A ≠ B)"]
ws.append(hdr)
for c in ws[2]: c.font = Font(name=F,bold=True,color="FFFFFF"); c.fill = HEAD; c.alignment = Alignment(wrap_text=True); c.border = B
first = 3
for n,p in enumerate(pairs,1):
    r = ws.max_row+1
    ws.append([n,p['m'],p['run'],p['iid'],p['prop'],None,None,f'=IF(OR(F{r}="",G{r}=""),"",IF(F{r}=G{r},1,0))',None])
    for c in ws[r]: c.font = Font(name=F,size=10); c.border = B
    for col in "FGI": ws[f"{col}{r}"].fill = YEL
last = ws.max_row
for k,v in dict(A=6,B=10,C=9,D=6,E=11,F=12,G=12,H=8,I=16).items(): ws.column_dimensions[k].width = v
ws.freeze_panes = "A3"

R = wb.create_sheet("Kappa")
rngF, rngG, rngE, rngD = (f"Consolidação!{c}{first}:{c}{last}" for c in "FGED")
def block(title, row, X, Y, cond=None):
    # X,Y = column letters; cond = optional item filter ("<>F4")
    xr = f"Consolidação!${X}${first}:${X}${last}"; yr = f"Consolidação!${Y}${first}:${Y}${last}"; dr = f"Consolidação!$D${first}:$D${last}"
    c = f',{dr},"<>F4"' if cond else ""
    R.cell(row,1,title).font = Font(name=F,bold=True)
    labels = ["Pares com as duas decisões","Ambos 1","Ambos 0","X=1, Y=0","X=0, Y=1","Acordo observado (Po)","Acordo esperado (Pe)","Kappa de Cohen"]
    f = [f'=COUNTIFS({xr},"<>"{c},{yr},"<>"{c})' if False else f'=SUMPRODUCT((LEN({xr})>0)*(LEN({yr})>0){"*("+dr+"<>\"F4\")" if cond else ""})',
         f'=COUNTIFS({xr},1,{yr},1{c})', f'=COUNTIFS({xr},0,{yr},0{c})',
         f'=COUNTIFS({xr},1,{yr},0{c})', f'=COUNTIFS({xr},0,{yr},1{c})',
         f'=IF(B{row+1}=0,"",(B{row+2}+B{row+3})/B{row+1})',
         f'=IF(B{row+1}=0,"",((B{row+2}+B{row+4})*(B{row+2}+B{row+5})+(B{row+3}+B{row+5})*(B{row+3}+B{row+4}))/B{row+1}^2)',
         f'=IF(OR(B{row+1}=0,B{row+7}=1),"",(B{row+6}-B{row+7})/(1-B{row+7}))']
    for i,(l,fx) in enumerate(zip(labels,f),1):
        R.cell(row+i,1,l).font = Font(name=F); cc = R.cell(row+i,2,fx); cc.font = Font(name=F)
        if i>=6: cc.number_format = "0.000"
    return row+10
row = 1
R.cell(row,1,"X/Y indicam os dois lados de cada comparação. Análise principal = seis itens (sem F4).").font = Font(name=F,italic=True); row = 3
row = block("Avaliador A × Avaliador B — seis itens (principal)", row, "F","G", cond=True)
row = block("Avaliador A × Avaliador B — sete itens (com F4)", row, "F","G")
row = block("Avaliador A × proposta do artigo — seis itens", row, "F","E", cond=True)
row = block("Avaliador B × proposta do artigo — seis itens", row, "G","E", cond=True)
R.column_dimensions['A'].width = 52; R.column_dimensions['B'].width = 14
wb.save("consolidacao_kappa.xlsx")
