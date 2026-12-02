// Gera o PDF da homologação: cada página é a tela exata (1600x900, em 2x), no estado final (?pdf=1).
//   node fonte/gerar-pdf.mjs [endereço do deck] [saída.pdf]
// Abre com a página que leva ao site (pdf-capa.html). Diferente das credenciais, o resto também é clicável:
//  - os itens do pedido e os botões "ir para" levam à página certa (link interno);
//  - cada botão "Baixar ... PDF" baixa o original em projetos.75lab.com.br;
//  - o PDF original de cada documento vai anexado dentro do arquivo (painel de anexos + clipe na página do anexo);
//  - e-mails e links do site abrem normalmente.
import { chromium } from '/Volumes/hd caique becker/Mac Caique/Projetos/ariuno-videos/node_modules/playwright/index.mjs';
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';

const RAIZ = fileURLToPath(new URL('..', import.meta.url));
const BASE = process.argv[2] || pathToFileURL(RAIZ + 'index.html').href;
const SAIDA = process.argv[3] || RAIZ + 'NGV-homologacao-75LAB.pdf';
const PASTA = process.env.PASTA_PAGINAS || '';
const QUALIDADE = 86, W = 960, H = 540, PX = 3200, PY = 1800, K = W / 1600;
const SITE = 'https://projetos.75lab.com.br/ngv-homologacao-75lab/';

const navegador = await chromium.launch({ channel: 'chrome' });
const pg = await navegador.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 });
pg.on('pageerror', (e) => console.log('erro na página:', e.message));
await pg.goto(BASE.replace(/#.*$/, '') + (BASE.includes('?') ? '&' : '?') + 'pdf=1#1', { waitUntil: 'load', timeout: 120000 });
await pg.evaluate(() => document.fonts.ready);
const telas = await pg.evaluate(() => [...document.querySelectorAll('.tela')].map((t) => ({ id: t.id, anexo: t.dataset.anexo || '' })));
if (PASTA) mkdirSync(PASTA, { recursive: true });

const paginas = [];
// página de abertura: só existe no PDF e leva para a apresentação publicada (link na página inteira)
const capa = await navegador.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 });
await capa.goto(pathToFileURL(RAIZ + 'pdf-capa.html').href, { waitUntil: 'load' });
await capa.evaluate(() => document.fonts.ready);
await capa.waitForTimeout(500);
const jpgCapa = await capa.screenshot({ type: 'jpeg', quality: QUALIDADE });
if (PASTA) writeFileSync(`${PASTA}/00.jpg`, jpgCapa);
paginas.push({ jpg: jpgCapa, links: [{ x: 0, y: 0, w: 1600, h: 900, uri: SITE }], clipe: null, tela: { id: 'abertura', anexo: '' } });
await capa.close();
for (let n = 1; n <= telas.length; n++) {
  await pg.evaluate((n) => { location.hash = '#' + n; }, n);
  await pg.waitForFunction((n) => document.querySelector('#cont').textContent.startsWith(String(n).padStart(2, '0')), n, { timeout: 60000 });
  await pg.evaluate(async () => {
    const vis = [...document.querySelectorAll('.tela.ativa img')];
    await Promise.race([Promise.all(vis.map((i) => i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; }))), new Promise((r) => setTimeout(r, 15000))]);
    await document.fonts.ready;
  });
  await pg.waitForTimeout(500);
  const jpg = await pg.screenshot({ type: 'jpeg', quality: QUALIDADE });
  if (PASTA) writeFileSync(`${PASTA}/${String(n).padStart(2, '0')}.jpg`, jpg);
  // áreas clicáveis da tela, em px do palco
  const links = await pg.evaluate(() => {
    const t = document.querySelector('.tela.ativa'), out = [];
    t.querySelectorAll('a[href],[data-ir]').forEach((el) => {
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height || el.closest('.so-tela') || getComputedStyle(el).visibility === 'hidden') return;
      const h = el.getAttribute('href') || '';
      let alvo = null;
      if (el.dataset.ir) alvo = { tela: el.dataset.ir };
      else if (h.startsWith('docs/')) alvo = { doc: decodeURIComponent(h.slice(5)) };
      else if (/^(https?:|mailto:)/.test(h)) alvo = { uri: h };
      if (alvo) out.push({ x: r.left, y: r.top, w: r.width, h: r.height, ...alvo });
    });
    const clipe = t.querySelector('.so-pdf');
    const c = clipe && clipe.getBoundingClientRect();
    return { links: out, clipe: c && c.width ? { x: c.right, y: c.top } : null };
  });
  paginas.push({ jpg, ...links, tela: telas[n - 1] });
  console.log('página', n, telas[n - 1].id, Math.round(jpg.length / 1024) + ' KB', links.links.length, 'links');
}
await navegador.close();

// ------------------------------------------------------------------ PDF
const partes = [], offs = [];
let tam = 0, prox = 1;
const novo = () => prox++;
const poe = (b) => { const buf = Buffer.isBuffer(b) ? b : Buffer.from(b, 'latin1'); partes.push(buf); tam += buf.length; };
const obj = (id, corpo) => { offs[id] = tam; poe(`${id} 0 obj\n`); corpo(); poe('\nendobj\n'); };
const txt = (s) => '<FEFF' + Buffer.from(s, 'utf16le').swap16().toString('hex').toUpperCase() + '>';
const ret = (l) => `[${(l.x * K).toFixed(2)} ${(H - (l.y + l.h) * K).toFixed(2)} ${((l.x + l.w) * K).toFixed(2)} ${(H - l.y * K).toFixed(2)}]`;

const idCat = novo(), idPags = novo();
const ids = paginas.map(() => ({ pag: novo(), cont: novo(), img: novo() }));
const indiceTela = (v) => 1 + (/^\d+$/.test(v) ? +v - 1 : telas.findIndex((t) => t.id === v));  // +1: a abertura

// documentos anexados: só os que têm página de anexo
const docs = {};
for (const t of telas) if (t.anexo && !docs[t.anexo]) {
  docs[t.anexo] = { fs: novo(), ef: novo(), pagina: telas.indexOf(t) + 1, bytes: readFileSync(RAIZ + 'docs/' + t.anexo) };
}

poe('%PDF-1.6\n%\xE2\xE3\xCF\xD3\n');
paginas.forEach((p, i) => {
  const { pag, cont, img } = ids[i];
  const annots = [];
  for (const l of p.links) {
    let acao = '';
    if (l.tela) { const k = indiceTela(l.tela); if (k >= 1) acao = `/Dest [${ids[k].pag} 0 R /Fit]`; }
    else if (l.doc) acao = `/A << /S /URI /URI (${SITE}docs/${l.doc}) >>`;  // baixa o original do site
    else if (l.uri) acao = `/A << /S /URI /URI (${l.uri}) >>`;
    if (acao) annots.push(`<< /Type /Annot /Subtype /Link /Rect ${ret(l)} /Border [0 0 0] /F 4 ${acao} >>`);
  }
  if (p.tela.anexo && docs[p.tela.anexo] && p.clipe) {
    const r = { x: p.clipe.x + 14, y: p.clipe.y, w: 28, h: 40 };
    annots.push(`<< /Type /Annot /Subtype /FileAttachment /Rect ${ret(r)} /F 4 /Name /Paperclip /C [0.004 0.635 0.565] /FS ${docs[p.tela.anexo].fs} 0 R /Contents ${txt('PDF original: ' + p.tela.anexo)} >>`);
  }
  const conteudo = `q ${W} 0 0 ${H} 0 0 cm /Im0 Do Q`;
  obj(pag, () => poe(`<< /Type /Page /Parent ${idPags} 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /XObject << /Im0 ${img} 0 R >> >> /Contents ${cont} 0 R${annots.length ? ` /Annots [${annots.join(' ')}]` : ''} >>`));
  obj(cont, () => poe(`<< /Length ${conteudo.length} >>\nstream\n${conteudo}\nendstream`));
  obj(img, () => { poe(`<< /Type /XObject /Subtype /Image /Width ${PX} /Height ${PY} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${p.jpg.length} >>\nstream\n`); poe(p.jpg); poe('\nendstream'); });
});
for (const [nome, dd] of Object.entries(docs)) {
  obj(dd.ef, () => { poe(`<< /Type /EmbeddedFile /Subtype /application#2Fpdf /Length ${dd.bytes.length} /Params << /Size ${dd.bytes.length} >> >>\nstream\n`); poe(dd.bytes); poe('\nendstream'); });
  obj(dd.fs, () => poe(`<< /Type /Filespec /F (${nome}) /UF ${txt(nome)} /Desc ${txt(telas[dd.pagina - 1].id)} /AFRelationship /Data /EF << /F ${dd.ef} 0 R /UF ${dd.ef} 0 R >> >>`));
}
const nomes = Object.keys(docs).sort();
const arvore = nomes.length ? ` /Names << /EmbeddedFiles << /Names [${nomes.map((n) => `(${n}) ${docs[n].fs} 0 R`).join(' ')}] >> >> /AF [${nomes.map((n) => `${docs[n].fs} 0 R`).join(' ')}]` : '';
obj(idCat, () => poe(`<< /Type /Catalog /Pages ${idPags} 0 R${arvore} /PageMode /UseNone >>`));
obj(idPags, () => poe(`<< /Type /Pages /Count ${paginas.length} /Kids [${ids.map((x) => `${x.pag} 0 R`).join(' ')}] >>`));
const idInfo = novo();
obj(idInfo, () => poe(`<< /Title ${txt('75 LAB · Homologação NGV · Conexão Farma 2027')} /Author (75 LAB) >>`));
const xref = tam, ult = prox - 1;
poe(`xref\n0 ${ult + 1}\n0000000000 65535 f \n`);
for (let i = 1; i <= ult; i++) poe(`${String(offs[i]).padStart(10, '0')} 00000 n \n`);
poe(`trailer\n<< /Size ${ult + 1} /Root ${idCat} 0 R /Info ${idInfo} 0 R >>\nstartxref\n${xref}\n%%EOF\n`);
writeFileSync(SAIDA, Buffer.concat(partes));
console.log('PDF', SAIDA, Math.round(tam / 1024 / 1024 * 10) / 10 + ' MB,', paginas.length, 'páginas,', Object.keys(docs).length, 'anexo(s)');
