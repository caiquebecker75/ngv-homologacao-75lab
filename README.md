# NGV × 75 LAB · Homologação de fornecedor (Conexão Farma 2027)

Apresentação em HTML no padrão das credenciais (palco 1600×900, identidade do 75lab.com.br) com os 7 itens que a NGV pediu: cartão CNPJ e QSA, certidões, portfólio, 3 referências, cronograma, proposta e pagamento, e a explicação do endereço fiscal × escritório.

- `fonte/telas.html` · conteúdo das telas; `fonte/ngv.css` · estilo das telas; `fonte/base.css` e `fonte/icones.svg` · copiados de `institucional-75lab`; `fonte/deck.js` · navegação das credenciais + download no artifact.
- `python3 -I fonte/build.py` monta `index.html`, `assets/deck.css|js` e `NGV-homologacao-75LAB.html` (arquivo único, imagens dentro). O cronograma fica em `LINHAS` e `MARCOS` dentro do build.
- `node fonte/gerar-pdf.mjs` gera `NGV-homologacao-75LAB.pdf` direto do `index.html` (sem servidor).

## Documentos para baixar
Cada PDF em `docs/` listado em `DOCS` (build.py) vira botão de download no HTML e uma tela de anexo no fim.
No PDF, o botão baixa o original do site, e o arquivo também vai embutido no PDF (painel de anexos / clipe na página do anexo).

Para incluir as certidões quando chegarem:
1. Salve em `docs/` com os nomes `certidao-federal.pdf`, `certidao-estadual-sp.pdf`, `certidao-municipal-sbc.pdf`, `certidao-trabalhista-cndt.pdf`, `certidao-fgts-crf.pdf`.
2. Gere a imagem de cada uma: `swift fonte/pdfpng.swift docs/certidao-federal.pdf assets/img/doc-federal 1400` e converta para JPG (`sips -s format jpeg ...`). Os prefixos são `doc-federal`, `doc-estadual`, `doc-municipal`, `doc-cndt`, `doc-fgts`.
3. Rode o build e o gerador de PDF de novo, depois `git add -A && git commit && git push` para atualizar o site.

## Publicação
Publicado no GitHub Pages em https://projetos.75lab.com.br/ngv-homologacao-75lab/ (repositório caiquebecker75/ngv-homologacao-75lab, branch main). O PDF abre com uma página que leva ao site (`pdf-capa.html`, QR gerado por `python3 fonte/qr.py`) e os botões de download do PDF apontam para `docs/` no site.

Anotações internas ficam em `PENDENCIAS.md`, fora do repositório (.gitignore), porque o repositório é público.
