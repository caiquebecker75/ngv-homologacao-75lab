"""Monta a homologação NGV: fonte/telas.html + ícones + moldura -> index.html; CSS e JS -> assets/.
Também gera NGV-homologacao-75LAB.html, um arquivo só (CSS, JS e imagens dentro), para mandar ou publicar.

Rodar: python3 -I fonte/build.py
- Cronograma: edite LINHAS abaixo.
- Documentos: cada PDF em docs/ listado em DOCS vira botão de download e uma tela de anexo no fim.
  Se o arquivo não existir, a tela mostra "PDF em anexo" no lugar do botão.
"""
import base64
import datetime as dt
import pathlib
import re
import time

RAIZ = pathlib.Path(__file__).resolve().parent.parent
F = RAIZ / 'fonte'
V = time.strftime('%Y%m%d%H%M%S')
PDF = 'NGV-homologacao-75LAB.pdf'
SITE = 'https://projetos.75lab.com.br/ngv-homologacao-75lab/'

# ---------------------------------------------------------------- documentos
# arquivo em docs/ -> (id da tela de anexo, título, órgão/descrição)
DOCS = {
    '75LAB-cartao-CNPJ.pdf': ('anexo-cnpj', 'Cartão CNPJ', 'Comprovante de Inscrição e de Situação Cadastral · Receita Federal'),
    'certidao-federal.pdf': ('anexo-federal', 'Certidão federal', 'Receita Federal / PGFN · positiva com efeitos de negativa'),
    'certidao-estadual-sp.pdf': ('anexo-estadual', 'Certidão estadual', 'Estado de São Paulo · débitos tributários'),
    'certidao-municipal-sbc.pdf': ('anexo-municipal', 'Certidão municipal', 'Prefeitura de São Bernardo do Campo · ISS'),
    'certidao-trabalhista-cndt.pdf': ('anexo-cndt', 'CNDT', 'Tribunal Superior do Trabalho · débitos trabalhistas'),
    'certidao-fgts-crf.pdf': ('anexo-fgts', 'CRF do FGTS', 'Caixa Econômica Federal · regularidade do FGTS'),
}


def imagens_doc(nome):
    """Páginas do PDF já convertidas em assets/img/doc-<id>-N.jpg (fonte/pdfpng.swift)."""
    ident = DOCS[nome][0].replace('anexo-', '')
    return sorted((RAIZ / 'assets' / 'img').glob(f'doc-{ident}-*.jpg'))


def botao(m):
    nome = m.group(1)
    if (RAIZ / 'docs' / nome).exists():
        return (f'<a class="botao baixa" href="docs/{nome}" download="{nome}" data-doc="{DOCS[nome][0]}" data-cursor="Baixar">'
                '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M6 10l6 6 6-6M4 20h16"/></svg>Baixar PDF</a>')
    print('  sem arquivo:', nome)
    return '<span class="anexo-off">PDF em anexo</span>'


def anexos():
    out = []
    for nome, (ident, titulo, desc) in DOCS.items():
        if not (RAIZ / 'docs' / nome).exists():
            continue
        pags = imagens_doc(nome)
        if not pags:
            print('  sem imagem do documento (rode fonte/pdfpng.swift):', nome)
            continue
        for k, img in enumerate(pags):
            parte = f' · página {k + 1}' if len(pags) > 1 else ''
            out.append(f'''
<section id="{ident}{'' if k == 0 else '-' + str(k + 1)}" class="tela s-anx" data-tema="claro" data-titulo="Anexo · {titulo}{parte}" data-cap="(A) Anexos" data-anexo="{nome}">
  <span class="eyebrow anima"><b>Anexo</b> · {desc}</span>
  <h2 class="anima d1">{titulo}, <span class="onda t-teal">documento original.</span></h2>
  <p class="lead anima d2">Reprodução do documento oficial{parte}. O arquivo original em PDF, com os dados de emissão, segue junto.</p>
  <div class="acoes anima d3">
    <a class="botao cheio baixa" href="docs/{nome}" download="{nome}" data-cursor="Baixar"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M6 10l6 6 6-6M4 20h16"/></svg>Baixar {titulo} · PDF</a>
  </div>
  <p class="so-pdf">O botão acima baixa o original do site. O mesmo PDF também vai anexado a este arquivo: no Acrobat ou no Preview, painel de anexos (clipe) ou o clipe desta página, <b>{nome}</b>.</p>
  <div class="folha anima dir d2"><img src="assets/img/{img.name}" alt="{titulo}"></div>
</section>''')
    return '\n'.join(out)


# ---------------------------------------------------------------- cronograma
INI, FIM = dt.date(2026, 12, 1), dt.date(2027, 3, 24)
HOJE = dt.date(2026, 12, 2)
MESES = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ']
# (rótulo, quem, [(tipo, início, fim, texto)])  tipo: bar | ngv | off | est | ev
LINHAS = [
    ('Homologação e contrato', '75 LAB e NGV', [('bar', '02/12/2026', '17/12/2026', 'docs + assinatura até 17/12')]),
    ('Férias coletivas', '75 LAB', [('off', '18/12/2026', '04/01/2027', '18/12 a 04/01')]),
    ('Layout final', 'NGV aprova', [('ngv', '05/01/2027', '05/02/2027', 'ajuste das marcas · aprovar até 05/02')]),
    ('Produção · 20 dias úteis', '75 LAB', [('bar', '05/02/2027', '08/03/2027', '05/02 a 08/03, sem o Carnaval')]),
    ('Credenciais e ancoragem', 'NGV', [('ngv', '16/02/2027', '03/03/2027', 'até 03/03')]),
    ('Pré-montagem e inspeção', '75 LAB', [('bar', '09/03/2027', '10/03/2027', '09 e 10/03')]),
    ('Montagem', '75 LAB · Expo Center Norte', [('est', '13/03/2027', '15/03/2027', '13 a 15/03')]),
    ('Feira', 'Conexão Farma 2027', [('ev', '16/03/2027', '18/03/2027', '16 a 18/03')]),
    ('Desmontagem', '75 LAB', [('est', '18/03/2027', '19/03/2027', '18 (após 20h) e 19/03')]),
]
MARCOS = [('17/12/2026', '1ª · 50%', ''), ('30/01/2027', '2ª · 25%', ''), ('28/02/2027', '3ª · 25%', ''), ('16/03/2027', 'abertura', 'ev')]


def d(s):
    dd, mm, aa = s.split('/')
    return dt.date(int(aa), int(mm), int(dd))


def x(s, fim=False):
    data = d(s) if isinstance(s, str) else s
    return ((data - INI).days + (1 if fim else 0)) / ((FIM - INI).days + 1) * 100


def gantt():
    grade = []
    m = dt.date(INI.year, INI.month, 1)
    while m <= FIM:
        ano = f'<small>{str(m.year)[2:]}</small>' if m.month in (12, 1) else ''
        grade.append((x(max(m, INI)), f'{MESES[m.month - 1]}{ano}'))
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    sems = []
    s = INI + dt.timedelta(days=(7 - INI.weekday()) % 7)
    while s <= FIM:
        sems.append(x(s))
        s += dt.timedelta(days=7)
    fundo = ''.join(f'<i class="g-sem" style="left:{p:.2f}%"></i>' for p in sems)
    fundo += ''.join(f'<i class="g-mes" style="left:{p:.2f}%"></i>' for p, _ in grade)
    cab = ''.join(f'<i class="g-mes" style="left:{p:.2f}%"><span>{t}</span></i>' for p, t in grade)
    html = [f'<div class="gantt anima d2"><div class="g-lin g-cab"><div class="g-rot"></div><div class="g-trilho">{cab}'
            f'<i class="g-hoje" style="left:{x(HOJE):.2f}%"><span>HOJE · 02/12</span></i></div></div>']
    for rot, quem, barras in LINHAS:
        cls = 'ngv' if quem.startswith('NGV') else ''
        itens = ''
        for tipo, a, b, txt in barras:
            l, r = x(a), x(b, fim=True)
            itens += f'<i class="g-bar {tipo}" style="left:{l:.2f}%;width:{r - l:.2f}%"></i>'
            if r > 72:  # perto do fim: texto à esquerda da barra
                itens += f'<span class="g-txt esq" style="right:{100 - l + .6:.2f}%">{txt}</span>'
            else:
                itens += f'<span class="g-txt" style="left:{r + .6:.2f}%">{txt}</span>'
        html.append(f'<div class="g-lin"><div class="g-rot"><b>{rot}</b><small class="{cls}">{quem}</small></div>'
                    f'<div class="g-trilho">{fundo}{itens}</div></div>')
    ms = ''.join(f'<i class="g-marco {c}" style="left:{x(a):.2f}%"></i><span class="g-mtxt" style="left:{x(a):.2f}%">{t}<br>{a[:5]}</span>' for a, t, c in MARCOS)
    html.append(f'<div class="g-lin marcos"><div class="g-rot"><b>Pagamentos e marcos</b><small>parcelas da proposta</small></div><div class="g-trilho">{fundo}{ms}</div></div></div>')
    html.append('<div class="legenda anima d3"><span><i style="background:var(--lime)"></i>75 LAB, prazo de contrato</span>'
                '<span><i style="border:2px solid var(--teal-2);background:repeating-linear-gradient(45deg,rgba(6,198,174,.35) 0 4px,transparent 4px 9px)"></i>Responsabilidade NGV</span>'
                '<span><i style="background:repeating-linear-gradient(45deg,rgba(242,241,233,.32) 0 6px,rgba(242,241,233,.08) 6px 12px)"></i>Férias coletivas</span>'
                '<span><i style="background:var(--paper)"></i>No pavilhão · janela a confirmar no manual</span>'
                '<span><i style="background:var(--teal-2)"></i>Feira aberta</span></div>')
    return '\n'.join(html)


# ---------------------------------------------------------------- montagem
css = (F / 'base.css').read_text() + (F / 'ngv.css').read_text()
js = (F / 'deck.js').read_text()
(RAIZ / 'assets' / 'deck.css').write_text(css)
(RAIZ / 'assets' / 'deck.js').write_text(js)
(RAIZ / 'versao.txt').write_text(V)

telas = (F / 'telas.html').read_text()
telas = re.sub(r'\{\{DL:([\w.-]+)\}\}', botao, telas)
telas = telas.replace('{{GANTT}}', gantt()).replace('{{ANEXOS}}', anexos())
assert '{{' not in telas, re.findall(r'\{\{[^}]*\}\}', telas)
total = len(re.findall(r'class="tela ', telas))
icones = (F / 'icones.svg').read_text()


def pagina(css_tag, js_tag):
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta id="versaoDeck" content="{V}">
<title>75 LAB · Homologação NGV</title>
<meta name="description" content="Homologação da 75 LAB como fornecedora do estande NGV na Conexão Farma 2027: cartão CNPJ, QSA, certidões, portfólio, referências, cronograma, proposta e endereço.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;900&family=Space+Grotesk:wght@400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
{css_tag}
</head>
<body>

{icones}
<div id="wrap"><div id="stage" class="t-escuro capa">

{telas}
  <header id="topo">
    <div class="marcas">
      <img class="lab m-escuro" src="assets/75lab-lime.png" alt="75 LAB"><img class="lab m-claro" src="assets/75lab-black.png" alt="75 LAB"><span class="x">×</span><span class="cli">NGV</span>
    </div>
    <div class="dir"><span class="cap" id="capTxt"></span><a id="btnPdf" href="{PDF}" download="{PDF}" data-cursor="Baixar" aria-label="Baixar a apresentação em PDF"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M6 10l6 6 6-6M4 20h16"/></svg>Baixar PDF</a><button id="btnSumario" data-sumario data-cursor="Abrir"><span><i></i><i></i><i></i></span>Sumário</button></div>
  </header>
  <footer id="rodape">
    <span class="assin">75 LAB · Homologação NGV · Conexão Farma 2027</span>
    <div class="nav"><button id="ant" aria-label="Tela anterior" data-cursor="Voltar">←</button><span id="cont">01 / {total:02d}</span><button id="prox" aria-label="Próxima tela" data-cursor="Seguir">→</button></div>
  </footer>
  <div id="prog"><i></i></div>
  <div id="wipe"><img src="assets/75lab-black.png" alt=""></div>
  <nav id="sumario" aria-label="Sumário"><button class="botao mini fechar" data-cursor="Fechar">Fechar ✕</button><h2>Sumário · <span>Homologação NGV</span></h2><ol id="sumLista"></ol></nav>
  <div class="grao"></div>
</div></div>

<div id="caixa" role="dialog" aria-label="Imagem ampliada"><button class="fechar" data-cursor="Fechar">Fechar ✕</button><img id="cxImg" alt=""><p id="cxTxt"></p></div>
<div id="cursor"></div><div id="anel"><span id="anelTxt"></span></div>
<div id="gire"><img src="assets/75lab-lime.png" alt="75 LAB"><div class="tel"></div><h3>Gire o celular</h3><p>A apresentação foi desenhada na horizontal. Deitado, o celular mostra a tela inteira.</p><button class="botao mini" id="verAssim">Ver assim mesmo</button><a class="botao mini" href="{PDF}" download="{PDF}">Baixar PDF</a></div>

{js_tag}
</body>
</html>
'''


ATUALIZA = '''<script>
// o GitHub Pages guarda o HTML por 10 min: se já existe versão nova, recarrega com ela
fetch('versao.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(v=>{v=v.trim();if(v&&v!==document.getElementById('versaoDeck').content&&!location.search.includes('v='+v)){const u=new URL(location.href);u.searchParams.set('v',v);location.replace(u);}}).catch(()=>{});
</script>'''
(RAIZ / 'index.html').write_text(pagina(f'<link rel="stylesheet" href="assets/deck.css?v={V}">\n<link rel="icon" href="assets/75lab-lime.png">\n' + ATUALIZA, f'<script src="assets/deck.js?v={V}"></script>'))

# arquivo único: imagens em base64, CSS e JS dentro (os PDFs continuam em docs/ ao lado)
def embute(m):
    p = RAIZ / m.group(2)
    mime = 'image/png' if p.suffix == '.png' else 'image/jpeg'
    return f'{m.group(1)}"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"'


unico = pagina(f'<style>{css}</style>', f'<script>{js}</script>')
unico = re.sub(r'(src=|data-amplia=)"(assets/[\w./-]+\.(?:jpg|png))"', embute, unico)
(RAIZ / 'NGV-homologacao-75LAB.html').write_text(unico)
print('ok', total, 'telas, versão', V, '· arquivo único', len(unico) // 1024, 'KB')


# ---------------------------------------------------------------- capa do PDF (só o gerador de PDF usa)
curto = SITE.replace('https://', '').rstrip('/')
(RAIZ / 'pdf-capa.html').write_text(f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<title>Homologação NGV · abrir em HTML</title>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;900&family=Space+Grotesk:wght@400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/deck.css?v={V}">
<style>
html,body{{width:1600px;height:900px;overflow:hidden;background:var(--ink-2)}}
.abre{{position:absolute;inset:0;padding:96px 120px;color:var(--paper);background:radial-gradient(700px circle at 78% 42%,rgba(192,238,78,.12),transparent 70%),var(--ink-2)}}
.abre .marcas{{display:flex;align-items:center;gap:16px}}
.abre .marcas .lab{{height:44px}}.abre .marcas span{{font-family:var(--mono);opacity:.6}}.abre .marcas b{{font-family:var(--titulo);font-weight:900;font-size:40px}}
.abre .eyebrow{{display:block;margin:64px 0 18px;color:var(--lime)}}
.abre h1{{font-size:104px;line-height:.98;width:900px}}
.abre h1 em{{font-style:normal;color:var(--lime)}}
.abre p{{font-size:21px;line-height:1.45;width:780px;margin:26px 0 38px;opacity:.88}}
.abre .botao{{font-size:17px;padding:24px 30px;gap:16px}}
.abre .botao b{{font-size:24px}}
.abre .url{{display:block;font-family:var(--mono);font-size:14px;letter-spacing:.06em;margin-top:22px;color:var(--lime)}}
.abre .qr{{position:absolute;right:120px;top:210px;width:340px;background:var(--paper);color:var(--ink);padding:22px;text-align:center;box-shadow:14px 14px 0 var(--lime)}}
.abre .qr img{{width:100%;display:block;margin-bottom:14px}}
.abre .qr b{{display:block;font-family:var(--titulo);font-weight:900;font-size:28px;text-transform:uppercase;line-height:1}}
.abre .qr small{{display:block;font-family:var(--mono);font-size:11px;margin-top:8px;opacity:.7}}
.abre .pe{{position:absolute;left:120px;right:120px;bottom:56px;font-family:var(--mono);font-size:11px;letter-spacing:.1em;text-transform:uppercase;opacity:.55;display:flex;justify-content:space-between}}
</style>
</head>
<body>
<div class="abre">
  <div class="marcas"><img class="lab" src="assets/75lab-lime.png" alt="75 LAB"><span>×</span><b>NGV</b></div>
  <span class="eyebrow">Antes de começar · Homologação NGV · Conexão Farma 2027</span>
  <h1>Esta apresentação foi feita <em>em HTML.</em></h1>
  <p>Este PDF mostra cada tela parada. No link, a apresentação tem navegação, fotos ampliadas e os documentos oficiais para baixar com um clique.</p>
  <a class="botao cheio" href="{SITE}">Clique aqui para acessar a apresentação completa <b>↗</b></a>
  <span class="url">{curto}</span>
  <div class="qr"><img src="assets/qr/deck.png" alt="QR da apresentação"><b>No celular, aponte a câmera</b><small>{curto}</small></div>
  <div class="pe"><span>75 LAB · Estratégia, Design e Produção</span><span>As páginas a seguir são a versão em PDF</span></div>
</div>
</body>
</html>
''')
