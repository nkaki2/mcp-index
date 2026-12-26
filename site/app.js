"use strict";
/* Bilingual UI: Japanese (default) / English.
   Switch with the header buttons or ?lang=en / ?lang=ja (en.html redirects to ?lang=en).
   The 60 hand-written annotations stay in Japanese; in English mode only the item
   title and the category / key / transport labels are translated, and a notice
   says the annotation body is in Japanese. No full translation is attempted. */
const params = new URLSearchParams(location.search);
let lang = params.get("lang") === "en" ? "en" : "ja";
const state = { items: [], annCount: 0, regCount: 0, syncedAt: "", truncated: false, hasReg: false };
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const linkify = (s) => esc(s).replace(/https?:\/\/[^\s）)。、]+/g,
  (u) => `<a href="${u}" rel="noopener noreferrer">${u}</a>`);

const STR = {
  ja: {
    htmlLang: "ja",
    title: "個人で使えるMCPサーバ一覧",
    description: "個人が実際に使える公開MCPサーバを、分野・キー要否・接続方式で探せる静的索引。人手注釈と公式レジストリ同期の二層構成。",
    lead: "公的データ・統計・地理・気象・学術・医療など、個人が実際に使える公開MCPサーバの索引です。人手で確認した注釈（キー入手方法・個人利用可否）と、公式MCPレジストリの機械同期を二層で表示します。",
    warn: "注意: キー要否・接続方式の機械判定は server.json の自己申告に基づきます（OAuth型は「不要」と誤判定しうる）。接続前に提供者と利用規約を確認してください。自分のAPIキー／アプリケーションIDを第三者のリモートサーバへ渡さないでください。本サイトはキー預かり・代理取得・接続仲介を行いません。",
    controlsLabel: "検索と絞り込み",
    searchPlaceholder: "名前・説明・提供者で検索",
    searchLabel: "検索",
    layerLabel: "層", categoryLabel: "分野", keyLabel: "キー要否", transportLabel: "接続方式",
    allLayers: "すべての層", annotationOnly: "人手注釈のみ", registryOnly: "公式レジストリ同期のみ",
    allCategories: "すべての分野",
    keyAll: "キー要否: すべて",
    transportAll: "接続方式: すべて",
    empty: "該当する項目がありません。",
    footer: `データ出典: 人手注釈は各項目の出典URL参照（注釈本文は CC BY 4.0）。公式レジストリのメタデータは <a href="https://registry.modelcontextprotocol.io">Official MCP Registry</a>（CC0 1.0）。公式レジストリは現在previewであり、内容は予告なく変わりえます。`,
    annotation: "人手注釈", registry: "レジストリ同期",
    keyPrefix: "キー: ",
    fields: { provider: "提供者", summary: "できること", transport: "接続方式", key: "APIキー", muse: "Muse見込み", source: "出典" },
    details: "詳細メモ",
    bodyNote: "",
    count: (n) => `${n}件` + (n > 500 ? "（先頭500件を表示）" : ""),
    meta: (s) => `人手注釈 ${s.annCount}件` +
      (s.hasReg ? ` / 公式レジストリ同期 ${s.regCount}件（${s.syncedAt}${s.truncated ? "、上限で打ち切り" : ""}）` : " / 公式レジストリ同期データなし"),
  },
  en: {
    htmlLang: "en",
    title: "MCP Servers Usable by Individuals",
    description: "A static index of public MCP servers that individuals can actually use, searchable by field, API-key requirement, and transport. Two layers: hand-written annotations and a machine sync of the official registry.",
    lead: "An index of public MCP servers that individuals can actually use — public data, statistics, geography, weather, academia, medicine, and more. It shows two layers: hand-checked annotations (how to obtain a key, whether personal use is allowed) and a machine sync of the official MCP Registry.",
    warn: "Note: machine judgements of key requirement and transport are based on each server.json self-declaration (OAuth-based servers may be misjudged as \u201cno key needed\u201d). Check the provider and its terms before connecting. Never hand your own API key / application ID to a third-party remote server. This site does not hold keys, obtain them on your behalf, or broker connections.",
    controlsLabel: "Search and filters",
    searchPlaceholder: "Search by name, description, provider",
    searchLabel: "Search",
    layerLabel: "Layer", categoryLabel: "Field", keyLabel: "API key requirement", transportLabel: "Transport",
    allLayers: "All layers", annotationOnly: "Hand-written annotations only", registryOnly: "Official registry sync only",
    allCategories: "All fields",
    keyAll: "API key: all",
    transportAll: "Transport: all",
    empty: "No matching entries.",
    footer: `Sources: hand-written annotations cite a source URL per entry (annotation text under CC BY 4.0). Official registry metadata is from the <a href="https://registry.modelcontextprotocol.io">Official MCP Registry</a> (CC0 1.0). The official registry is currently in preview and its contents may change without notice.`,
    annotation: "Hand-written annotation", registry: "Registry sync",
    keyPrefix: "Key: ",
    fields: { provider: "Provider", summary: "What it does", transport: "Transport", key: "API key", muse: "Outlook with Muse", source: "Source" },
    details: "Detailed notes (in Japanese)",
    bodyNote: "Annotation body is in Japanese (not translated).",
    count: (n) => `${n} entries` + (n > 500 ? " (showing first 500)" : ""),
    meta: (s) => `${s.annCount} hand-written annotations` +
      (s.hasReg ? ` / ${s.regCount} from the official registry sync (${s.syncedAt}${s.truncated ? ", truncated at the page limit" : ""})` : " / no official registry sync data"),
  },
};

/* Label translations for values stored in Japanese in the data files.
   Filtering keeps using the Japanese values; only display text changes. */
const LABEL_EN = {
  // categories
  "日本の公的データ": "Japanese public data",
  "海外の公的・学術": "Overseas public & academic",
  "人口・政策・選挙・統計": "Population, policy, elections & statistics",
  "医療": "Medicine",
  "レジストリ同期": "Registry sync",
  // key requirement / transport
  "不要": "No key needed",
  "必要": "Key required",
  "任意/未確認": "Optional / unconfirmed",
  "未確認": "Unconfirmed",
  "リモートHTTP": "Remote HTTP",
  "ローカル実行": "Local (stdio)",
  "リモート/ローカル両方": "Both remote & local",
  "両方": "Both",
  // key basis
  "本文記載": "as stated in annotation",
  "判定材料なし": "no basis to judge",
  "宣言上 (server.json)": "as declared (server.json)",
  // tags
  "地理・防災": "Geography & disaster prevention",
  "統計": "Statistics",
  "経済・金融": "Economy & finance",
  "環境・宇宙": "Environment & space",
  "学術・文献": "Academia & literature",
  "選挙・政治": "Elections & politics",
  "交通": "Transport",
  "法令・行政": "Law & administration",
  "図書": "Libraries & books",
  "気象": "Weather",
  "知識": "Knowledge",
  // kind (official / community etc.)
  "公式": "Official",
  "公式サンプル": "Official sample",
  "公式・統計": "Official · statistics",
  "準公式": "Quasi-official",
  "公式・図書館": "Official · library",
  "公式・気象": "Official · weather",
  "公式・経済統計": "Official · economic statistics",
  "公式・学術": "Official · academic",
  "公式・生命科学": "Official · life sciences",
  "公式・知識": "Official · knowledge",
  "公式・ドキュメントのみ": "Official · documentation only",
  "公式・公共データ基盤": "Official · public data platform",
  "公式・地図・天気": "Official · maps & weather",
  "公式・地図": "Official · maps",
  "公式レジストリ": "Official registry",
  "コミュニティ製": "Community-made",
  "コミュニティ／民間製": "Community / private",
  "コミュニティ製・気象": "Community-made · weather",
  "コミュニティ製・学術": "Community-made · academic",
  "コミュニティ製・文献横断": "Community-made · cross-literature",
  "コミュニティ製・図書": "Community-made · libraries",
  "コミュニティ製・国会会議録": "Community-made · Diet minutes",
  "コミュニティ製・地図": "Community-made · maps",
  "コミュニティ製・交通、要注意": "Community-made · transport, caution",
  "コミュニティ製・ミクロデータ": "Community-made · microdata",
  "民間運営": "Privately run",
  "民間製": "Privately made",
  "明記": "Explicitly noted",
  "要注意": "Caution",
};
const label = (v) => (lang === "en" ? (LABEL_EN[v] || v) : v);

/* English titles for the 60 hand-written annotations, keyed by annotation id.
   Titles that are already English product names are kept as-is. */
const TITLE_EN = {
  "1-1": "Geospatial MCP Server (MLIT Geospatial MCP Server), alpha",
  "1-2": "MLIT DATA PLATFORM MCP Server",
  "1-3": "PLATEAU MCP Server",
  "1-4": "J-Grants MCP Server",
  "1-5": "Administrative Procedure Data Analysis MCP Server",
  "1-6": "JAXA Earth API MCP sample",
  "1-7": "estat-mcp",
  "1-8": "e-Stat MCP (N-3 / AI HYVE)",
  "1-9": "japan-gov-mcp",
  "1-10": "Japanese public data set (9 servers)",
  "1-11": "JMA Data MCP / tenki",
  "1-12": "cinii-mcp",
  "1-13": "jp-lit-mcp",
  "1-14": "ndl-mcp",
  "1-15": "japan-parliament-mcp-server",
  "1-16": "Seiji-DB (political database) MCP",
  "1-17": "JP Election Discovery MCP Server",
  "1-18": "jstage-mcp / e-gov-law-mcp / bank-of-japan-mcp-server",
  "1-19": "edinet-mcp / gBizINFO family",
  "1-20": "Municipal open data family",
  "1-21": "GSI Vector Tile MCP App",
  "1-22": "Calil for AI (library holdings search)",
  "1-23": "ODPT MCP (community-made, transport) + official ODPT API key",
  "1-24": "norikae-mcp",
  "2-1": "NASA Earthdata MCP",
  "2-2": "ECMWF MCP server",
  "2-3": "World Bank Data360 MCP Server",
  "2-4": "FRED MCP Connector",
  "2-5": "OpenAlex MCP server",
  "2-6": "NCBI COG MCP",
  "2-7": "Wikidata MCP",
  "2-8": "Wikimedia Enterprise docs MCP server",
  "2-9": "Data Commons MCP server",
  "2-10": "U.S. Census Bureau Data API MCP",
  "2-11": "Google Maps Experience agent tools",
  "2-12": "Mapbox MCP Server",
  "2-13": "Community-made: weather, earthquakes, space, environment",
  "2-14": "Community-made: academic search",
  "2-15": "Community-made: maps, transport, government catalogues",
  "3-1": "Japan (population, policy, elections, statistics)",
  "3-2": "Worldbank MCP Server (cyanheads)",
  "3-3": "OECD-MCP (isakskogstad)",
  "3-4": "Eurostat MCP Server (cyanheads)",
  "3-5": "IMF Data MCP (c-cf)",
  "3-6": "UN SDG Indicators MCP Server (cyanheads)",
  "3-7": "Socio-Economic Data MCP (fpanier)",
  "3-8": "DBnomics MCP (Pipeworx)",
  "3-9": "Global Statistics MCP Server (Our World in Data, cyanheads)",
  "3-10": "Monitly MCP / Statistics of the World MCP",
  "3-11": "US Government Public Data MCP Server (arvindrk)",
  "3-12": "US Economic Analysis MCP Server (data-analyst-mcp, zsu)",
  "3-13": "IPUMS MCP (hesscl)",
  "3-14": "U.S. elections family",
  "3-15": "UK ONS family",
  "4-1": "Anthropic-hosted family (no key, remote)",
  "4-2": "Official data-institution family (no key, remote)",
  "4-3": "Community-made: literature, trials, drugs, public health",
  "4-4": "Japanese medical family",
  "4-5": "Servers touching personal health records / wearables",
  "4-6": "Diagnosis / triage family",
};
const displayTitle = (i) =>
  (lang === "en" && i.layer === "annotation" && TITLE_EN[i.id]) ? TITLE_EN[i.id] : i.title;

function applyLang() {
  const t = STR[lang];
  document.documentElement.lang = t.htmlLang;
  document.title = t.title;
  const meta = document.querySelector('meta[name="description"]');
  if (meta) meta.setAttribute("content", t.description);
  $("site-title").textContent = t.title;
  $("lead").textContent = t.lead;
  $("warn").textContent = t.warn;
  $("controls").setAttribute("aria-label", t.controlsLabel);
  $("q").placeholder = t.searchPlaceholder;
  $("q").setAttribute("aria-label", t.searchLabel);
  $("layer").setAttribute("aria-label", t.layerLabel);
  $("category").setAttribute("aria-label", t.categoryLabel);
  $("key").setAttribute("aria-label", t.keyLabel);
  $("transport").setAttribute("aria-label", t.transportLabel);
  const setOpt = (sel, value, text) => {
    const o = [...$(sel).options].find((x) => x.value === value);
    if (o) o.textContent = text;
  };
  setOpt("layer", "", t.allLayers);
  setOpt("layer", "annotation", t.annotationOnly);
  setOpt("layer", "registry", t.registryOnly);
  setOpt("category", "", t.allCategories);
  for (const o of $("category").options) if (o.value) o.textContent = label(o.value);
  setOpt("key", "", t.keyAll);
  const keyJa = { "不要": "キー不要", "必要": "キー必要" };
  for (const o of $("key").options) if (o.value) o.textContent = lang === "ja" ? (keyJa[o.value] || o.value) : label(o.value);
  setOpt("transport", "", t.transportAll);
  for (const o of $("transport").options) if (o.value)
    o.textContent = lang === "ja" && o.value === "リモート/ローカル両方" ? "両方" : label(o.value);
  $("empty").textContent = t.empty;
  $("footer-source").innerHTML = t.footer;
  $("meta").textContent = t.meta(state);
  $("lang-ja").setAttribute("aria-pressed", String(lang === "ja"));
  $("lang-en").setAttribute("aria-pressed", String(lang === "en"));
}

function setLang(next) {
  lang = next === "en" ? "en" : "ja";
  const url = new URL(location.href);
  if (lang === "en") url.searchParams.set("lang", "en");
  else url.searchParams.delete("lang");
  history.replaceState(null, "", url);
  applyLang();
  render();
}

async function load() {
  const [ann, reg] = await Promise.all([
    fetch("data/annotations.json").then(r => r.ok ? r.json() : { items: [] }).catch(() => ({ items: [] })),
    fetch("data/registry-index.json").then(r => r.ok ? r.json() : { items: [] }).catch(() => ({ items: [] })),
  ]);
  const annItems = (ann.items || []).map(i => ({ ...i, name: i.title, description: i.summary }));
  const regItems = (reg.items || []).map(i => ({
    ...i, title: i.title || i.name, kind: "公式レジストリ", category: "レジストリ同期",
    tags: [], provider: "", summary: i.description,
    transport_detail: [...(i.remote_urls || []), ...(i.packages || [])].join(" / "),
    key_detail: "", muse_outlook: "", source: i.website || i.repository || "",
    urls: [i.website, i.repository, ...(i.remote_urls || [])].filter(Boolean), notes: "",
  }));
  state.items = [...annItems, ...regItems];
  state.annCount = annItems.length;
  state.regCount = regItems.length;
  state.syncedAt = reg.synced_at || "";
  state.truncated = !!reg.truncated;
  state.hasReg = !!reg.synced_at;
  const cats = [...new Set(state.items.map(i => i.category).filter(Boolean))].sort();
  for (const c of cats) {
    const o = document.createElement("option"); o.value = c; o.textContent = c;
    $("category").appendChild(o);
  }
  applyLang();
  render();
}

function matches(i) {
  const q = $("q").value.trim().toLowerCase();
  if ($("layer").value && i.layer !== $("layer").value) return false;
  if ($("category").value && i.category !== $("category").value) return false;
  if ($("key").value && i.key_required !== $("key").value) return false;
  if ($("transport").value && i.transport !== $("transport").value) return false;
  if (!q) return true;
  const hay = [i.title, TITLE_EN[i.id] || "", i.name, i.summary, i.provider, i.kind, i.category,
    label(i.category), (i.tags || []).join(" "), i.notes].join(" ").toLowerCase();
  return q.split(/\s+/).every(w => hay.includes(w));
}

function card(i) {
  const t = STR[lang];
  const keyCls = i.key_required === "不要" ? "key-free" : i.key_required === "必要" ? "key-need" : "";
  const badges = [
    i.layer === "annotation" ? t.annotation : t.registry,
    label(i.kind), label(i.category), ...(i.tags || []).map(label),
  ].filter(Boolean).map(b => `<span class="badge">${esc(b)}</span>`).join("");
  const rows = [
    [t.fields.provider, i.provider], [t.fields.summary, i.summary],
    [t.fields.transport, i.transport_detail || label(i.transport)],
    [t.fields.key, i.key_detail], [t.fields.muse, i.muse_outlook], [t.fields.source, i.source],
  ].filter(([, v]) => v).map(([k, v]) =>
    `<p><span class="label">${esc(k)}:</span> ${linkify(v)}</p>`).join("");
  const bodyNote = (lang === "en" && i.layer === "annotation" && t.bodyNote)
    ? `<p class="body-note">${esc(t.bodyNote)}</p>` : "";
  const notes = i.notes ? `<details><summary>${esc(t.details)}</summary><pre>${linkify(i.notes)}</pre></details>` : "";
  return `<article class="card">
    <h2>${esc(displayTitle(i))}</h2>
    <div class="badges">${badges}
      <span class="badge ${keyCls}">${esc(t.keyPrefix)}${esc(label(i.key_required))}${i.key_basis ? ` (${esc(label(i.key_basis))})` : ""}</span>
      <span class="badge">${esc(label(i.transport))}</span></div>
    ${bodyNote}${rows}${notes}</article>`;
}

function render() {
  const shown = state.items.filter(matches);
  $("list").innerHTML = shown.slice(0, 500).map(card).join("");
  $("empty").hidden = shown.length > 0;
  $("count").textContent = STR[lang].count(shown.length);
}

for (const id of ["q", "layer", "category", "key", "transport"])
  $(id).addEventListener("input", render);
$("lang-ja").addEventListener("click", () => setLang("ja"));
$("lang-en").addEventListener("click", () => setLang("en"));
applyLang();
load();
