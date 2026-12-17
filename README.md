# SafeWay API — documentação

Site estático com os guias da SafeWay API e a referência dos endpoints, migrado do Stoplight.
A referência usa o [Stoplight Elements](https://github.com/stoplightio/elements) **9.0.30**.

## Estrutura

```
documentation/
├── index.html              # Guides: mostra os artigos de docs/
├── reference.html          # API Reference: Stoplight Elements com a spec
├── docs/
│   ├── toc.json            # ordem, grupos e títulos do menu dos guias
│   └── *.md                # artigos (o mesmo markdown do Stoplight)
├── specs/
│   └── safeway.json        # spec OpenAPI 3.0
├── assets/
│   ├── images/             # imagens usadas pelos artigos e o logo
│   ├── css/site.css
│   ├── js/guides.js        # menu, rotas e links dos guias
│   └── vendor/stoplight-markdown.js  # componente de markdown do Stoplight (gerado)
├── tools/stoplight-markdown/         # receita que gera o arquivo acima
├── tools/build_site.py     # confere os guias e monta _site/ para publicar
├── .github/workflows/pages.yml  # valida e publica no GitHub Pages
├── postman/                # collection do Postman (não aparece no site)
├── .spectral.yaml          # regras do linter
└── .nojekyll               # faz o GitHub Pages servir os arquivos como estão
```

Você não precisa gerar nada à mão. As páginas leem os arquivos `.md` e a spec quando abrem. Para publicar uma mudança, edite o arquivo e faça push na `main`: o workflow valida e publica.

## Visual igual ao Stoplight

Os artigos são desenhados com o mesmo componente que o Stoplight usava (`@stoplight/markdown-viewer`) e com o CSS do Elements. Por isso as abas, os blocos de código escuros, os destaques (`>`) e os diagramas mermaid ficam iguais aos de antes.

Esse componente é feito em React e não tem versão pronta para o navegador. Por isso ele foi empacotado num arquivo só, `assets/vendor/stoplight-markdown.js`, que fica no repositório. Só é preciso gerar de novo para atualizar a versão do componente:

```bash
cd tools/stoplight-markdown && npm install && npm run build
```

## Guias (`index.html`)

- **Adicionar um artigo:** crie `docs/<nome>.md` e inclua uma linha em `docs/toc.json`. Artigo que não está no `toc.json` não aparece no menu.
- **Endereços:** `index.html#/<arquivo-sem-.md>`, ou `#/<arquivo>/<âncora>` para ir direto a uma seção. Exemplo: `#/resource_deposits/handling-users-bank-accounts`.
- **Markdown:** tudo o que o Stoplight suportava (é o mesmo componente).
- **Links:**
  - `./outro.md#secao` leva ao artigo e à seção.
  - `../reference/SafeWay.json/paths/~1deposits/post` leva ao endpoint na referência, pelo `operationId` dele.
  - Os nomes dos arquivos de spec que esses links podem citar ficam em `SPEC_PAGES`, no começo de `assets/js/guides.js`.

## Referência (`reference.html`)

- `router="hash"`, porque a hospedagem é estática.
- `hideTryIt="true"`: sem o botão "Try it".
- `hideInternal="true"`: esconde da navegação as operações com `x-internal: true`, caso alguma apareça (veja "Conteúdo interno" abaixo).
- Atenção: se você mudar o `operationId` de uma operação, o endereço dela na referência muda. Os links dos guias se ajustam sozinhos, mas links salvos fora do site deixam de funcionar.

## Validar antes de enviar

São as mesmas verificações que a publicação automática faz:

```bash
npx @stoplight/spectral-cli@6.17.1 lint "specs/*.json" --fail-severity=error
```

```bash
python3 tools/build_site.py --check
```

O Spectral bloqueia só em **erro**. Três regras foram rebaixadas para aviso em `.spectral.yaml` porque não quebram a página. São exemplos que não batem com o schema e `$ref` com outras propriedades ao lado, e o motivo está explicado no arquivo.

O `build_site.py` confere os guias:
- os arquivos do `toc.json` existem;
- os links entre artigos apontam para artigos que existem;
- os links para endpoints apontam para operações que existem e não são internas;
- as imagens existem.

## Testar localmente

```bash
python3 -m http.server 8080
```

Abra http://localhost:8080. Abrir o arquivo direto (`file://`) não funciona, porque o navegador bloqueia o carregamento dos `.md` e da spec (CORS).

## Publicar no GitHub Pages

A publicação é feita pelo workflow `.github/workflows/pages.yml`:

- **Push na `main`:** roda o Spectral e o `build_site.py`. Se os dois passarem, publica. Se algum falhar, nada é publicado e o site no ar continua com a versão anterior.
- **Pull request:** só valida. Para bloquear o merge quando falhar, marque o check "Validar spec e guias" como obrigatório em **Settings → Branches** (regra da `main`).

O que vai para o site é só a pasta `_site/`, montada pelo `build_site.py`. Ficam de fora `postman/`, `tools/`, o README e os artigos com `internal: true`.

### Conteúdo interno

**Este repositório é público:** tudo o que entra nele, inclusive pelo histórico de commits, fica visível para qualquer pessoa. Endpoints e textos internos **não devem ser commitados aqui**: nem na spec, nem em `docs/`. Apagar depois não resolve, porque o conteúdo continua nos commits antigos.

Como rede de segurança, o `build_site.py` ainda tira da spec publicada:
- as operações com `x-internal: true`;
- as tags que ficarem sem endpoint;
- os schemas usados só por essas operações.

Ele também deixa de fora do site os artigos com `internal: true`. Mas isso só protege o site, não o repositório.

### Configuração (uma vez, por quem administra o repositório)

1. **Settings → Pages → Build and deployment → Source:** escolha **GitHub Actions**.
2. Rode o workflow: faça um push na `main` ou use **Actions → Validar e publicar → Run workflow**.
3. O endereço aparece no resumo da execução e em **Settings → Pages**: `https://<conta>.github.io/<repositorio>/`.

> Pages em repositório **privado** só funciona se o dono da conta tiver plano pago (GitHub Pro, Team ou Enterprise). Mesmo assim, o site publicado é público.

### Domínio próprio (opcional)

1. Em **Settings → Pages → Custom domain**, preencha o domínio, por exemplo `docs.thesafeway.com.br`.
2. No seu provedor de DNS, crie um registro `CNAME` de `docs` apontando para `<conta>.github.io`.
3. Marque **Enforce HTTPS** quando ficar disponível.

Com publicação por GitHub Actions não é preciso criar arquivo `CNAME` no repositório.

## Versões fixas das bibliotecas

| Biblioteca | Versão | Onde |
| --- | --- | --- |
| @stoplight/elements (JS e CSS) | 9.0.30 | `reference.html` e `index.html` (unpkg) |
| @stoplight/markdown-viewer | 5.7.2 | `tools/stoplight-markdown/package.json` |
| mermaid | 9.4.3 | carregado pelo markdown-viewer (unpkg), a mesma versão do Stoplight |
