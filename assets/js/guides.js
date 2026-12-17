// Página de guias (index.html): mostra os artigos de docs/*.md com o mesmo
// componente de markdown do Stoplight (@stoplight/markdown-viewer, empacotado
// em assets/vendor/stoplight-markdown.js). Assim abas, blocos de código,
// callouts e diagramas mermaid ficam iguais ao que era no Stoplight.
//
// A ordem e os títulos do menu vêm de docs/toc.json.
// Rotas: #/<arquivo-sem-.md> e #/<arquivo-sem-.md>/<âncora>.
import { renderMarkdown } from "../vendor/stoplight-markdown.js";

// Links do Stoplight para a spec ("../reference/<arquivo>/paths/...") viram
// links para a página de referência correspondente.
// Chave: nome do arquivo como aparece nos links dos artigos.
const SPEC_PAGES = {
  "SafeWay.json": { page: "reference.html", spec: "specs/safeway.json" },
};

const content = document.getElementById("content");
const nav = document.getElementById("nav");
const pager = document.getElementById("pager");
const cache = new Map();
const specs = new Map();
let toc = [];
let currentDoc = null;

const docId = (file) => file.replace(/\.md$/, "");
const flatItems = () => toc.flatMap((group) => group.items);

function parseRoute() {
  const hash = decodeURIComponent(location.hash.replace(/^#\/?/, ""));
  const [doc, ...rest] = hash.split("/");
  return { doc: doc || docId(flatItems()[0].file), anchor: rest.join("/") };
}

// ---------- links ----------

function loadSpec(url) {
  if (!specs.has(url)) specs.set(url, fetch(url).then((r) => r.json()).catch(() => ({})));
  return specs.get(url);
}

// JSON pointer -> rota do Stoplight Elements (router="hash"):
//   "/paths/~1deposits/post" -> "#/operations/<operationId>"
//   sem operationId          -> "#/paths/deposits/post"
function elementsRoute(spec, pointer) {
  const parts = pointer.split("/").filter(Boolean).map((p) => p.replace(/~1/g, "/").replace(/~0/g, "~"));
  if (parts[0] === "paths" && parts[1]) {
    const operationId = parts[2] && spec.paths?.[parts[1]]?.[parts[2]]?.operationId;
    if (operationId) return `#/operations/${operationId}`;
    const path = parts[1].replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "").toLowerCase();
    return `#/paths/${path}${parts[2] ? "/" + parts[2] : ""}`;
  }
  if (parts[0] === "components" && parts[1] === "schemas" && parts[2]) return `#/schemas/${parts[2]}`;
  return "#/";
}

async function rewriteUrl(url, doc) {
  const ref = url.match(/^(?:\.\.\/)*reference\/([^/]+)(\/.*)?$/);
  if (ref && SPEC_PAGES[ref[1]]) {
    const target = SPEC_PAGES[ref[1]];
    return target.page + elementsRoute(await loadSpec(target.spec), decodeURIComponent(ref[2] || ""));
  }
  if (url.startsWith("#")) return `#/${doc}/${url.slice(1)}`;
  const md = url.match(/^(?:\.\/)?([^/:#]+)\.md(?:#(.*))?$/);
  if (md) return `#/${md[1]}${md[2] ? "/" + md[2] : ""}`;
  if (url.startsWith("../assets/")) return url.slice(3);
  return url;
}

// Reescreve os links no texto do markdown antes de renderizar:
// [texto](url), ![alt](url), href="url" e src="url".
async function rewriteMarkdownLinks(md, doc) {
  const pattern = /(\]\()([^)\s]+)(\))|((?:href|src)=")([^"]+)(")/g;
  const urls = new Set();
  md.replace(pattern, (_, a, u1, b, c, u2) => urls.add(u1 || u2));
  const map = new Map();
  for (const url of urls) map.set(url, await rewriteUrl(url, doc));
  return md.replace(pattern, (_, a, u1, b, c, u2, d) => (a ? a + map.get(u1) + b : c + map.get(u2) + d));
}

// Links gerados pelo próprio componente (ex.: ícone de link ao lado dos
// títulos, "#secao") passam pelo roteador dos guias.
content.addEventListener("click", (event) => {
  const a = event.target.closest("a[href^='#']");
  if (!a || a.getAttribute("href").startsWith("#/")) return;
  event.preventDefault();
  location.hash = `#/${currentDoc}/${a.getAttribute("href").slice(1)}`;
});

// ---------- navegação ----------

function renderNav(current) {
  nav.innerHTML = "";
  for (const group of toc) {
    const title = document.createElement("div");
    title.className = "nav-group";
    title.textContent = group.group;
    nav.append(title);
    for (const item of group.items) {
      const a = document.createElement("a");
      a.href = `#/${docId(item.file)}`;
      a.textContent = item.title;
      if (docId(item.file) === current) a.setAttribute("aria-current", "page");
      nav.append(a);
    }
  }
}

function renderPager(current) {
  const items = flatItems();
  const i = items.findIndex((item) => docId(item.file) === current);
  const link = (item, cls, label) =>
    item ? `<a class="${cls}" href="#/${docId(item.file)}"><small>${label}</small>${item.title}</a>` : "";
  pager.innerHTML = link(items[i - 1], "prev", "Previous") + link(items[i + 1], "next", "Next");
}

async function loadDoc(doc) {
  if (!cache.has(doc)) {
    const res = await fetch(`docs/${doc}.md`);
    if (!res.ok) throw new Error(`docs/${doc}.md: HTTP ${res.status}`);
    const md = (await res.text()).replace(/^---\n[\s\S]*?\n---\n/, "");
    cache.set(doc, await rewriteMarkdownLinks(md, doc));
  }
  return cache.get(doc);
}

// O componente renderiza de forma assíncrona: espera o elemento aparecer.
let anchorObserver = null;

function scrollToAnchor(anchor) {
  anchorObserver?.disconnect();
  if (!anchor) return window.scrollTo(0, 0);
  const tryScroll = () => {
    const el = document.getElementById(anchor);
    if (el && content.contains(el)) {
      el.scrollIntoView();
      anchorObserver?.disconnect();
      return true;
    }
    return false;
  };
  if (tryScroll()) return;
  anchorObserver = new MutationObserver(tryScroll);
  anchorObserver.observe(content, { childList: true, subtree: true });
  setTimeout(() => anchorObserver?.disconnect(), 5000);
}

async function route() {
  const { doc, anchor } = parseRoute();
  if (doc !== currentDoc) {
    renderNav(doc);
    let md;
    try {
      md = await loadDoc(doc);
    } catch (err) {
      console.error(err);
      md = "# Page not found\n\nGo back to the [introduction](#/).";
      pager.innerHTML = "";
    }
    currentDoc = doc;
    renderMarkdown(content, md);
    renderPager(doc);
    const item = flatItems().find((i) => docId(i.file) === doc);
    document.title = `${item ? item.title : "Page not found"} · SafeWay API`;
  }
  scrollToAnchor(anchor);
}

async function start() {
  toc = await (await fetch("docs/toc.json")).json();
  window.addEventListener("hashchange", route);
  await route();
}

start();
