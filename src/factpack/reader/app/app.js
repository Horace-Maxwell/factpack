// The FactPack reader. No framework, no build step, no outside requests. Everything that comes from a story is set as
// text, never as HTML: the words are a model's, and the pages behind them are strangers'.
"use strict";

const TEXT = {
  en: {
    today: "Today", following: "Following", saved: "Saved", search: "Search", settings: "Settings", skip: "Skip to the edition",
    prev: "Earlier edition", next: "Later edition", calendar: "All editions", min: "{n} min", length: "How long do you have?", lengths: ["Brief", "Main", "All"],
    listen: "Listen", why: "Why it matters:", one: "One outlet", from: "{a}", more: "{a} and {n} more", save: "Save", unsave: "Saved",
    tick: "Show the line in the source", source: "Read it at {a}", headline: "Headline at {a}", since: "Continues from {d}", mine: "You follow {a}", new: "New since {d}: {a}",
    end: "That's all for {d}.", take: "The day in short", coming: "Coming up", numbers: "Numbers of the day",
    count: "{s} sources read, {i} new items, {n} stories chosen.", cut: "{n} sentences were cut because the sources didn't support them.",
    cut1: "One sentence was cut because the sources didn't support it.", hid: "{n} stories left out by your hidden words.", reveal: "Show them",
    resume: "Continue where you stopped: {n} of {m} read", back: "Back", context: "Background", nextup: "What to watch", views: "Other views",
    sources: "Sources", official: "Official", editorial: "Newsroom", community: "Community", aggregator: "Aggregator", research: "Research",
    story: "The story so far", follow: "Follow {a}", unfollow: "Following {a}", cutline: "{n} sentences of this story were cut: the sources didn't support them.",
    cutline1: "One sentence of this story was cut: the sources didn't support it.",
    cutshow: "Show what", cuthide: "Hide", cutwhy: {number: "“{a}” isn't in the sources.", name: "“{a}” isn't in the sources.", attribution: "The sources don't quote or cite {a}.", cause: "The sources don't give this cause."}, share: "Share", copied: "Copied", original: "Original headline",
    f_lead: "Companies, people, countries, or any word. Their stories come first in tomorrow's edition.", f_local: "These choices stay in this browser. Open the app with “factpack open” and they shape tomorrow's edition too.",
    f_add: "Follow", f_hint: "OpenAI, Japan, batteries…", f_try: "In your recent editions", f_none: "Nothing about these yet. New editions are searched too.", f_empty: "Follow something, and its stories from every edition collect here.",
    h_title: "Hidden", h_lead: "Stories with these words in the headline are left out.", h_add: "Hide", h_hint: "A name or a word", remove: "Remove {a}",
    s_empty: "Save a story to keep it here.", q_hint: "Search {n} editions", q_none: "No story matches “{q}”.", q_some: "{n} stories", q_many: "The newest {n} of {m} stories",
    look: "Appearance", auto: "Automatic", light: "Light", dark: "Dark", size: "Text size", sizes: ["Small", "Normal", "Large", "Largest"], face: "Typeface", sans: "Sans", serif: "Serif", lang: "Language",
    data: "Your choices", data_lead: "What you follow, hide, save and have read is kept on your own devices.", exp: "Save to a file", imp: "Load from a file", imp_bad: "That file isn't a FactPack backup.", imp_ok: "Loaded",
    keys: "Keyboard", k: [["j k", "Next or previous story"], ["Enter", "Open the story"], ["e", "Show the source line, one sentence after another"], ["s", "Save the story"], ["1 2 3", "Choose the length"], ["l", "Listen"], ["[ ]", "Earlier or later edition"], ["/", "Search"], ["Esc", "Back"]],
    play: "Play", pause: "Pause", stop: "Stop listening", skipto: "Next story", speed: "Speed", none: "No editions yet", none_lead: "Run “factpack daily” to write your first one, or “factpack demo” to see an invented one.",
    gone: "This edition isn't on this device.", offline: "You're offline and haven't opened this edition before.", about: "FactPack {v}. Every tick marks a sentence FactPack could trace to a line in its source.",
  },
  zh: {
    today: "今天", following: "关注", saved: "收藏", search: "搜索", settings: "设置", skip: "跳到正文",
    prev: "前一期", next: "后一期", calendar: "往期", min: "{n} 分钟", length: "你有多少时间？", lengths: ["速览", "要点", "全部"],
    listen: "收听", why: "为什么重要：", one: "单一来源", from: "{a}", more: "{a} 等 {m} 家", save: "收藏", unsave: "已收藏",
    tick: "查看原文依据", source: "阅读原文：{a}", headline: "{a} 的标题", since: "延续 {d} 的报道", mine: "你关注的{a}", new: "{d} 报道过，新进展：{a}",
    end: "{d}的新闻就到这里。", take: "今日判断", coming: "接下来", numbers: "今日数字",
    count: "读了 {s} 个信源、{i} 条新内容，选出 {n} 条。", cut: "有 {n} 句话在来源里找不到依据，已删去。", cut1: "有 1 句话在来源里找不到依据，已删去。",
    hid: "按你隐藏的词略去了 {n} 条。", reveal: "显示", resume: "接着读：已读 {n} / {m}", back: "返回", context: "背景", nextup: "接下来看什么", views: "不同说法",
    sources: "来源", official: "官方", editorial: "媒体", community: "社区", aggregator: "聚合", research: "研究",
    story: "事情经过", follow: "关注 {a}", unfollow: "已关注 {a}", cutline: "这条新闻有 {n} 句话在来源里找不到依据，已删去。", cutline1: "这条新闻有 1 句话在来源里找不到依据，已删去。",
    cutshow: "看看是哪句", cuthide: "收起", cutwhy: {number: "来源里没有“{a}”。", name: "来源里没有“{a}”。", attribution: "来源没有引用过 {a} 的话。", cause: "来源没有说明这个原因。"},
    share: "分享", copied: "已复制", original: "原标题",
    f_lead: "公司、人物、国家，或者任何一个词。明天的早报会优先选它们的新闻。", f_local: "这些选择只保存在这个浏览器里。用 factpack open 打开，才会影响明天的早报。",
    f_add: "关注", f_hint: "OpenAI、日本、电池……", f_try: "最近几期里出现过", f_none: "还没有相关新闻，之后的每一期都会查找。", f_empty: "关注之后，每一期里的相关新闻都会汇集在这里。",
    h_title: "隐藏", h_lead: "标题里有这些词的新闻不再出现。", h_add: "隐藏", h_hint: "名字或词", remove: "移除 {a}",
    s_empty: "收藏的新闻会放在这里。", q_hint: "搜索 {n} 期早报", q_none: "没有找到“{q}”。", q_some: "{n} 条", q_many: "最新 {n} 条，共 {m} 条",
    look: "外观", auto: "跟随系统", light: "浅色", dark: "深色", size: "字号", sizes: ["小", "标准", "大", "特大"], face: "字体", sans: "黑体", serif: "宋体", lang: "语言",
    data: "你的选择", data_lead: "关注、隐藏、收藏和阅读记录都只保存在你自己的设备上。", exp: "存成文件", imp: "从文件载入", imp_bad: "这不是 FactPack 的备份文件。", imp_ok: "已载入",
    keys: "快捷键", k: [["j k", "下一条、上一条"], ["Enter", "打开这条新闻"], ["e", "逐句查看原文依据"], ["s", "收藏"], ["1 2 3", "选择篇幅"], ["l", "收听"], ["[ ]", "前一期、后一期"], ["/", "搜索"], ["Esc", "返回"]],
    play: "播放", pause: "暂停", stop: "停止收听", skipto: "下一条", speed: "语速", none: "还没有早报", none_lead: "运行 factpack daily 生成第一期，或者用 factpack demo 看一期虚构的。",
    gone: "这台设备上没有这一期。", offline: "现在没有网络，而这一期之前没有打开过。", about: "FactPack {v}。带勾的句子，都能对应到来源里的一句原文。",
  },
};
const ICON = {
  today: "M4 5h16v14H4zM8 9h8M8 13h8", following: "M12 5v14M5 12h14", saved: "M7 4h10v16l-5-4-5 4z", search: "M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13M15.5 15.5 20 20",
  settings: "M4 7h9M17 7h3M4 17h3M11 17h9M15 5v4M9 15v4", prev: "M14 6l-6 6 6 6", next: "M10 6l6 6-6 6", calendar: "M5 6h14v13H5zM5 10h14M9 4v3M15 4v3",
  listen: "M4 10v4h4l5 4V6L8 10zM16.5 9a4 4 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11", tick: "M4 13l5 5L20 6", play: "M8 5v14l11-7z", pause: "M8 5v14M16 5v14", close: "M6 6l12 12M18 6L6 18",
  skipto: "M6 5v14l9-7zM18 5v14", share: "M12 15V4M8 8l4-4 4 4M5 13v7h14v-7",
};

// ------------------------------------------------------------------ small tools

const $ = (sel, el = document) => el.querySelector(sel), $$ = (sel, el = document) => [...el.querySelectorAll(sel)];
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  el.append(...kids.flat(9).filter(x => x != null && x !== false && x !== ""));
  return el;
}
function icon(name, cls) {
  const ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg"), p = document.createElementNS(ns, "path");
  svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("aria-hidden", "true"); if (cls) svg.setAttribute("class", cls);
  p.setAttribute("d", ICON[name]); svg.append(p); return svg;
}
const web = url => /^https?:\/\/(?![^/]*\.example(\/|$))/i.test(url || "") ? url : null;  // .example, the demo's, leads nowhere
const out = (url, ...kids) => web(url) ? h("a", {href: url, target: "_blank", rel: "noopener noreferrer"}, ...kids) : h("span", null, ...kids);

let index = null, lang = "en";
const T = (key, vars) => { const s = TEXT[lang][key]; return vars ? s.replace(/\{(\w+)\}/g, (_, k) => vars[k]) : s; };
const T1 = (key, n, vars) => T(n === 1 && TEXT[lang][key + "1"] ? key + "1" : key, {n, ...vars});
const date = (day, opts) => new Intl.DateTimeFormat(lang === "zh" ? "zh-CN" : "en-GB", {timeZone: "UTC", ...opts}).format(new Date(day + "T12:00:00Z"));
const longDay = day => date(day, {weekday: "long", day: "numeric", month: "long"}), shortDay = day => date(day, {day: "numeric", month: "short"});
const nameOf = x => (x && ((lang === "zh" ? x.name : x.name_en) || x.name)) || "";
const label = name => (lang === "zh" && index.zh && index.zh[name]) || name;
const official = term => index.names.find(n => [n, (index.zh || {})[n] || n].some(x => x.toLowerCase() === term.toLowerCase())) || term;
const words = s => s.trim().toLowerCase().split(/\s+/).filter(Boolean);

// what the reader chose; kept in this browser, and follow/hide also on the machine when it is there to ask
const blank = {theme: "auto", size: 2, face: "sans", lang: "", len: 1, rate: 1, follow: [], hide: [], saved: [], read: {}};
let my = {...blank}, linked = false;
try { my = {...blank, ...JSON.parse(localStorage.getItem("factpack") || "{}")}; } catch { /* private mode, or a damaged copy */ }
function keep(change) { Object.assign(my, change); try { localStorage.setItem("factpack", JSON.stringify(my)); } catch { /* no storage: this visit only */ } }
async function choose(change) {
  keep(change);
  if (!linked) return;
  try {
    const r = await fetch("api/interests", {method: "PUT", headers: {"Content-Type": "application/json", "X-FactPack": "1"}, body: JSON.stringify({follow: my.follow, hide: my.hide})});
    if (r.ok) keep(await r.json());
  } catch { /* offline: sent with the next change */ }
}
function dress() {
  const d = document.documentElement;
  if (my.theme === "auto") delete d.dataset.theme; else d.dataset.theme = my.theme;
  d.dataset.size = my.size; d.dataset.face = my.face;
  lang = TEXT[my.lang] ? my.lang : index && TEXT[index.language] ? index.language : "en";
  d.lang = lang === "zh" ? "zh-CN" : "en";
}
let sayTimer;
function say(msg) { $("#say").textContent = msg; clearTimeout(sayTimer); sayTimer = setTimeout(() => $("#say").textContent = "", 2600); }

const files = new Map();
function get(path) {
  if (!files.has(path)) files.set(path, fetch(`data/${path}.json`).then(r => r.ok ? r.json() : Promise.reject(new Error(r.status))).catch(e => { files.delete(path); throw e; }));
  return files.get(path);
}

// a followed or hidden word: names from the edition's own table, or the word itself in a headline
function matcher(term) {
  const esc = term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const re = /[a-z0-9]/i.test(term) ? new RegExp(`(?<![A-Za-z0-9])${esc}(?![A-Za-z0-9])`, "i") : new RegExp(esc);
  const low = term.toLowerCase();
  return (names, text) => (names || []).some(n => n.toLowerCase() === low) || re.test(text);
}
const about = (terms, names, text) => terms.find(t => matcher(t)(names, text));

// ------------------------------------------------------------------ the pieces of a story

const link = (day, id) => `#/d/${day}/${encodeURIComponent(id)}`;

/** Text whose names with a number, like Orca-3, never break at the hyphen. */
const whole = text => String(text || "").split(/([A-Za-z][\w.]*(?:-[\w.]*\d[\w.]*)+)/).map((x, i) => i % 2 && x.length < 24 ? h("span", {class: "nb"}, x) : x);
/** Text with a tick after every sentence that has a source line. */
function checked(parts, card) {
  return (parts || []).map(([text, ...src]) => {
    if (!src.length) return whole(text);
    const body = text.trimEnd(), tick = h("button", {class: "tick", type: "button", "aria-label": T("tick"), "aria-expanded": "false"}, icon("tick"));
    const last = body.match(/([^\s\u3000-\u9fff\uff00-\uffef]{1,24}|.{1,2})$/)[0];  // the tick never starts a line of its own
    const fact = h("span", {class: "fact"}, whole(body.slice(0, -last.length)), h("span", {class: "nb"}, last, tick));
    fact.addEventListener("click", e => { if (String(getSelection()) && e.detail) return; toggleNote(fact, src, card); });
    return [fact, text.slice(body.length)];
  });
}
function closeNote() {
  for (const n of $$(".note")) n.remove();
  for (const f of $$(".fact.open")) { f.classList.remove("open"); $(".tick", f).setAttribute("aria-expanded", "false"); }
}
function toggleNote(fact, [line, n, isHeadline], card) {
  const was = fact.classList.contains("open");
  closeNote();
  if (was) return;
  const source = (card.sources || [])[n];
  const note = h("aside", {class: "note"}, h("q", null, line.replace(/^[-*•#>\s]+/, "")), source && (web(source.url) ? out(source.url, T(isHeadline ? "headline" : "source", {a: source.name})) : h("span", {class: "where"}, source.name)));
  const block = fact.closest("p, h1, h3, blockquote, li"), box = fact.closest(".story, .whole");
  block.after(note);
  note.style.setProperty("--at", `${fact.getBoundingClientRect().top - box.getBoundingClientRect().top}px`);
  fact.classList.add("open"); $(".tick", fact).setAttribute("aria-expanded", "true");
}

function outlets(card) {
  const s = card.sources || [];
  if (!s.length) return "";
  const lead = out(s[0].url, s[0].name);
  if (s.length === 1) return [lead, " ", h("span", {class: "one"}, `(${T("one")})`)];
  const [a, b] = T("more", {a: "\u0000", n: s.length - 1, m: s.length}).split("\u0000");
  return [a, lead, b];
}
const isSaved = (day, id) => my.saved.some(s => s.day === day && s.id === id);
function saveButton(day, card) {
  const b = h("button", {class: "act", type: "button", "data-save": true, onclick: () => {
    const on = isSaved(day, card.id);
    keep({saved: on ? my.saved.filter(s => !(s.day === day && s.id === card.id)) : [{day, id: card.id, title: card.title, lede: card.lede || ""}, ...my.saved]});
    paint();
  }});
  const paint = () => { const on = isSaved(day, card.id); b.setAttribute("aria-pressed", on); b.setAttribute("aria-label", T(on ? "unsave" : "save")); b.title = T(on ? "unsave" : "save"); };
  b.append(icon("saved", "fill")); paint();
  return b;
}
function subName(card) {
  const sec = index.sections.find(s => s.key === card.section), sub = sec && sec.subs.find(s => s.key === card.sub);
  return nameOf(sub) || (card.sub ? card.sub_name : "") || nameOf(sec);
}

function storyCard(day, card) {
  const prev = (card.earlier || [])[0], mine = about(my.follow, card.names, `${card.title} ${card.original || ""}`);
  return h("article", {class: "story", "data-id": card.id, id: "s-" + card.id},
    (prev || mine) && h("p", {class: "since"}, mine && h("span", null, T("mine", {a: label(mine)})),
      prev && h("a", {href: link(prev.day, prev.id)}, card.new ? T("new", {d: shortDay(prev.day), a: card.new}) : T("since", {d: shortDay(prev.day)}))),
    h("h3", null, h("a", {href: link(day, card.id)}, whole(card.title))),
    h("p", {class: "text"}, card.body ? checked(card.body, card) : whole(card.lede)),
    card.why && h("p", {class: "why"}, h("b", null, T("why")), " ", whole(card.why)),
    h("div", {class: "from"}, h("span", null, outlets(card)), h("span", {class: "acts"}, saveButton(day, card))));
}

// ------------------------------------------------------------------ pages

const main = $("#main");
let page = {}, scrolls = {};
function show(...kids) { stopWatching(); main.replaceChildren(...kids.flat(9).filter(Boolean)); }

function rail(where, sections) {
  const places = ["today", "following", "saved", "search", "settings"].map(p =>
    h("a", {href: p === "today" ? "#/" : `#/${p}`, "aria-current": p === where ? "page" : null}, icon(p), T(p)));
  $("#rail").replaceChildren(h("a", {class: "brand", href: "#/"}, h("img", {src: "icon.svg", alt: ""}), index ? index.brand : "FactPack"), h("div", {class: "places"}, places),
    sections && h("div", {class: "sections"}, sections.map(([name, n, id]) =>
      h("a", {href: location.hash, onclick: e => { e.preventDefault(); $("#" + id).scrollIntoView(); }}, name, h("span", null, n)))) || "");
}

function dayBar(day) {
  const days = index.days.map(d => d.day), i = days.indexOf(day);
  const step = (j, name) => h("a", {href: days[j] ? `#/d/${days[j]}` : null, "aria-disabled": days[j] ? null : "true", "aria-label": T(name), title: T(name)}, icon(name));
  const box = h("div", {class: "calendar", hidden: true});
  const toggle = h("button", {type: "button", "aria-expanded": "false", "aria-label": T("calendar"), title: T("calendar"), onclick: () => {
    box.hidden = !box.hidden; toggle.setAttribute("aria-expanded", !box.hidden); if (!box.hidden) month(day.slice(0, 7));
  }}, icon("calendar"));
  const have = new Set(days), months = [...new Set(days.map(d => d.slice(0, 7)))];
  function month(m) {
    const [y, mo] = m.split("-").map(Number), first = new Date(Date.UTC(y, mo - 1, 1)).getUTCDay(), n = new Date(Date.UTC(y, mo, 0)).getUTCDate(), at = months.indexOf(m);
    const go = (j, name) => h("button", {type: "button", disabled: !months[j], "aria-label": T(name), onclick: () => month(months[j])}, icon(name));
    box.replaceChildren(h("header", null, go(at + 1, "prev"), date(m + "-01", {month: "long", year: "numeric"}), go(at - 1, "next")),
      h("div", {class: "grid"}, [4, 5, 6, 7, 8, 9, 10].map(d => h("b", null, date(`2026-01-${String(d).padStart(2, "0")}`, {weekday: "narrow"}))),
        Array.from({length: first}, () => h("i")), Array.from({length: n}, (_, k) => {
          const d = `${m}-${String(k + 1).padStart(2, "0")}`;
          return have.has(d) ? h("a", {href: `#/d/${d}`, "aria-current": d === day ? "date" : null}, k + 1) : h("span", null, k + 1);
        })));
  }
  return [h("div", {class: "days"}, step(i + 1, "prev"), step(i - 1, "next"), toggle), box];
}

function choices(label, options, now, pick, cls = "") {
  return h("div", {class: "length " + cls, role: "group", "aria-label": label}, options.map(([v, name]) =>
    h("button", {type: "button", "aria-pressed": String(v === now), onclick: () => pick(v)}, ...[name].flat())));
}

async function editionPage(day) {
  let ed;
  try { ed = await get("days/" + day); } catch { rail("today"); return show(dayBar(day), h("h1", null, longDay(day)), h("p", {class: "lead"}, T(navigator.onLine ? "gone" : "offline"))); }
  const lengths = ed.medium.length < ed.cards.length ? [0, 1, 2] : [0, 2], len = lengths.includes(my.len) ? my.len : 2, hides = card => about(my.hide, card.names, `${card.title} ${card.original || ""}`);
  const all = ed.cards, hidden = page.reveal === day ? [] : all.filter(hides), cards = all.filter(c => !hidden.includes(c));
  const setLen = n => { keep({len: n}); editionPage(day); };
  const groups = index.sections.map(s => [nameOf(s), cards.filter(c => c.section === s.key && (len === 2 || ed.medium.includes(c.id))), "sec-" + s.key]).filter(g => g[1].length);
  const known = new Set(index.sections.map(s => s.key)), rest = cards.filter(c => !known.has(c.section) && (len === 2 || ed.medium.includes(c.id)));
  if (rest.length) groups.push(["", rest, "sec-rest"]);
  const read = new Set(my.read[day] || []), left = cards.find(c => !read.has(c.id)), seen = cards.filter(c => read.has(c.id)).length;
  page = {...page, kind: "edition", day, ed, cards, title: longDay(day)};

  rail(day === index.days[0].day ? "today" : "", len ? groups.map(([n, c, id]) => [n, c.length, id]) : null);
  show(index.note && h("p", {class: "demo"}, index.note), dayBar(day), h("h1", null, longDay(day)), h("p", {class: "theme"}, ed.theme),
    h("div", {class: "tools"}, choices(T("length"), lengths.map(i => [i, [h("b", null, TEXT[lang].lengths[i]), h("small", null, T("min", {n: ed.minutes[i]}))]]), len, setLen, "times"),
      "speechSynthesis" in window && h("button", {class: "act", type: "button", onclick: listen}, icon("listen"), T("listen"))),
    len === 2 && seen > 2 && left && h("p", {class: "resume"}, h("button", {type: "button", onclick: () => $("#s-" + CSS.escape(left.id)).scrollIntoView()}, T("resume", {n: seen, m: cards.length}))),
    len === 0
      ? h("ol", {class: "brief"}, ed.short.filter(g => cards.some(c => c.id === g.id)).map(g => {
          const c = cards.find(x => x.id === g.id);
          return h("li", {"data-id": c.id}, h("a", {href: link(day, c.id)}, whole(c.title)), h("p", null, whole(g.line)));
        }))
      : groups.map(([name, cs, id]) => h("section", null, h("h2", {id}, name), cs.map(c => storyCard(day, c)))),
    ending(day, ed, hidden.length));
  if (len) watch(day);
  document.title = `${longDay(day)} · ${index.brand}`;
}

function ending(day, ed, hidden) {
  const rows = list => h("dl", {class: "pairs"}, list.map(([a, b, id]) => h("div", null, h("dt", null, a), h("dd", null, id && ed.cards.some(c => c.id === id) ? h("a", {href: link(day, id)}, b) : b))));
  const m = ed.meta || {}, num = n => new Intl.NumberFormat(lang).format(n);
  return h("section", {class: "end"}, h("h2", null, T("end", {d: date(day, {day: "numeric", month: "long"})})), h("p", null, ed.take),
    ed.numbers.length > 0 && [h("h3", null, T("numbers")), rows(ed.numbers.map(n => [n.value, n.what, n.id]))],
    ed.calendar.length > 0 && [h("h3", null, T("coming")), rows(ed.calendar.map(c => [/^\d{4}-\d\d-\d\d$/.test(c.when) ? shortDay(c.when) : c.when, c.what, c.id]))],
    h("p", {class: "count"}, m.sources && m.items ? T("count", {s: num(m.sources), i: num(m.items), n: ed.cards.length}) + (lang === "zh" ? "" : " ") : "", m.cut ? T1("cut", m.cut) : ""),
    hidden > 0 && h("p", {class: "count"}, T("hid", {n: hidden}), " ", h("button", {type: "button", class: "act", onclick: () => { page.reveal = day; editionPage(day); }}, T("reveal"))));
}

async function storyPage(day, id) {
  let ed, stories = {};
  try { [ed, stories] = await Promise.all([get("days/" + day), get("stories").catch(() => ({}))]); } catch { return editionPage(day); }
  const c = ed.cards.find(x => x.id === id);
  if (!c) return editionPage(day);
  const now = {day, id, title: c.title}, others = new Map([...c.earlier || [], ...stories[`${day}/${id}`] || []].map(x => [x.day + x.id, x]));
  const line = [now, ...others.values()].sort((a, b) => b.day.localeCompare(a.day));
  const part = (name, body) => body && h("section", null, h("h2", null, T(name)), body);
  page = {...page, kind: "story", day, ed, cards: [c], title: c.title};
  rail("");
  const chips = h("div", {class: "chips"}, (c.names || []).map(n => followChip(n)));
  show(h("a", {class: "back", href: `#/d/${day}`, onclick: e => { if (page.from) { e.preventDefault(); history.back(); } }}, icon("prev"), longDay(day)),
    h("article", {class: "whole", "data-id": c.id},
      h("h1", null, checked([[c.title, ...c.title_src || []]], c)), c.lede && h("p", {class: "theme"}, whole(c.lede)),
      h("div", {class: "tools"}, "speechSynthesis" in window && h("button", {class: "act", type: "button", onclick: listen}, icon("listen"), T("listen")),
        (() => { const b = saveButton(day, c); b.append(T("save")); return b; })(),
        h("button", {class: "act", type: "button", onclick: () => share(c)}, icon("share"), T("share"))),
      c.body && h("p", {class: "text"}, checked(c.body, c)),
      c.quote && h("blockquote", null, checked([[lang === "zh" ? `「${c.quote}」` : `“${c.quote}”`, ...c.quote_src || []]], c), c.speaker && h("footer", null, c.speaker)),
      part("why", c.why && h("p", null, whole(c.why))),
      part("context", c.context && h("p", null, checked(c.context, c))),
      part("nextup", c.next && h("p", null, checked(c.next, c))),
      part("views", c.views && h("ul", null, c.views.map(([who, ...v]) => h("li", null, who && h("b", {class: "label"}, who, lang === "zh" ? "：" : ": "), checked(v, c))))),
      line.length > 1 && part("story", h("ol", {class: "timeline"}, line.map(x => h("li", {"aria-current": x === now ? "true" : null},
        h("time", {datetime: x.day}, longDay(x.day)), x === now ? h("span", null, whole(x.title)) : h("a", {href: link(x.day, x.id)}, whole(x.title)))))),
      part("sources", c.sources && h("div", {class: "sources"}, c.sources.map(s => out(s.url, s.name, h("span", null, TEXT[lang][s.tier] || ""))))),
      c.original && h("p", {class: "count"}, T("original"), lang === "zh" ? "：" : ": ", c.original),
      c.cut && cutLines(c.cut),
      chips.childElementCount > 0 && chips));
  $(".whole h2") && $$(".whole h2").forEach(x => x.textContent = x.textContent.replace(/[:：]$/, ""));
  mark(day, id);
  document.title = `${c.title} · ${index.brand}`;
}

/** What the guards took out of a story, on request, struck through and with the reason. */
function cutLines(cut) {
  const list = h("ul", {class: "cuts", hidden: true}, cut.map(([text, kind, item]) => h("li", null, h("s", null, text), " ", TEXT[lang].cutwhy[kind] ? T("cutwhy")[kind].replace("{a}", item) : "")));
  const b = h("button", {class: "act", type: "button", "aria-expanded": "false", onclick: () => { list.hidden = !list.hidden; b.setAttribute("aria-expanded", !list.hidden); b.textContent = T(list.hidden ? "cutshow" : "cuthide"); }}, T("cutshow"));
  return h("div", {class: "count"}, T1("cutline", cut.length), " ", b, list);
}

function followChip(name, onChange, short) {
  const on = () => my.follow.some(f => f.toLowerCase() === name.toLowerCase());
  const b = h("button", {class: "chip", type: "button", onclick: async () => {
    await choose({follow: on() ? my.follow.filter(f => f.toLowerCase() !== name.toLowerCase()) : [...my.follow, name]});
    paint(); if (onChange) onChange();
  }});
  const paint = () => { b.setAttribute("aria-pressed", on()); b.replaceChildren(...short ? [icon("following"), label(name)] : [T(on() ? "unfollow" : "follow", {a: label(name)})]); b.setAttribute("aria-label", T(on() ? "unfollow" : "follow", {a: label(name)})); };
  paint(); return b;
}
async function share(c) {
  const url = c.sources && c.sources[0] && web(c.sources[0].url), text = [c.title, url].filter(Boolean).join("\n");
  if (navigator.share) { try { await navigator.share({title: c.title, url: url || undefined}); } catch { /* the reader changed their mind */ } return; }
  try { await navigator.clipboard.writeText(text); say(T("copied")); } catch { /* clipboard not allowed */ }
}

function hits(rows, terms = [], cap = 100) {
  const lit = text => {
    if (!terms.length) return text;
    const re = new RegExp(`(${terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "ig");
    return text.split(re).map((x, i) => i % 2 ? h("mark", null, x) : x);
  };
  return h("ul", {class: "hits"}, rows.slice(0, cap).map(([day, id, title, lede]) =>
    h("li", {"data-id": id}, h("time", {datetime: day}, longDay(day)), h("a", {href: link(day, id)}, lit(title)), lede && h("p", null, lit(lede)))));
}

async function followingPage() {
  rail("following"); document.title = `${T("following")} · ${index.brand}`;
  const form = (key, hint, button) => {
    const input = h("input", {type: "text", maxlength: 60, placeholder: T(hint), "aria-label": T(button), enterkeyhint: "done"});
    return h("form", {class: "add", onsubmit: async e => {
      e.preventDefault(); const v = official(input.value.trim().replace(/\s+/g, " "));
      if (v && !my[key].some(x => x.toLowerCase() === v.toLowerCase())) await choose({[key]: [...my[key], v]});
      followingPage();
    }}, input, h("button", {class: "button", type: "submit"}, T(button)));
  };
  const chips = key => my[key].length > 0 && h("div", {class: "chips"}, my[key].map(x => h("button", {class: "chip", type: "button", "aria-label": T("remove", {a: x}), onclick: async () => {
    await choose({[key]: my[key].filter(y => y !== x)}); followingPage();
  }}, label(x), icon("close"))));
  const rows = (await get("search").catch(() => [])).filter(([, , title, , original, names]) => about(my.follow, names, `${title} ${original}`));
  const fresh = index.names.filter(n => !my.follow.some(f => f.toLowerCase() === n.toLowerCase())).slice(0, 12);
  if (page.kind !== "following") return;
  show(h("h1", null, T("following")), h("p", {class: "lead"}, T("f_lead")), form("follow", "f_hint", "f_add"), chips("follow"),
    fresh.length > 0 && [h("p", {class: "lead gap"}, T("f_try")), h("div", {class: "chips"}, fresh.map(n => followChip(n, followingPage, true)))],
    my.follow.length ? rows.length ? hits(rows) : h("p", {class: "lead gap"}, T("f_none")) : h("p", {class: "lead gap"}, T("f_empty")),
    h("h2", null, T("h_title")), h("p", {class: "lead"}, T("h_lead")), form("hide", "h_hint", "h_add"), chips("hide"),
    !linked && h("p", {class: "count"}, T("f_local")));
}
function savedPage() {
  rail("saved"); document.title = `${T("saved")} · ${index.brand}`;
  show(h("h1", null, T("saved")), my.saved.length ? hits(my.saved.map(s => [s.day, s.id, s.title, s.lede]), [], 1000) : h("p", {class: "lead"}, T("s_empty")));
}
async function searchPage(q) {
  rail("search"); document.title = `${T("search")} · ${index.brand}`;
  const list = h("div"), input = h("input", {type: "search", value: q, placeholder: T("q_hint", {n: index.days.length}), "aria-label": T("search"), autocomplete: "off"});
  show(h("h1", null, T("search")), h("form", {class: "add", role: "search", onsubmit: e => { e.preventDefault(); input.blur(); }}, input), list);
  input.focus();
  const rows = await get("search").catch(() => []), texts = rows.map(r => `${r[2]} ${r[3]} ${r[4]} ${r[5].map(n => `${n} ${(index.zh || {})[n] || ""}`).join(" ")}`.toLowerCase());
  const run = () => {
    const terms = words(input.value);
    history.replaceState(null, "", input.value ? `#/search/${encodeURIComponent(input.value)}` : "#/search");
    if (!terms.length) return list.replaceChildren();
    const found = rows.filter((_, i) => terms.every(t => texts[i].includes(t)));
    list.replaceChildren(h("p", {class: "lead"}, !found.length ? T("q_none", {q: input.value.trim()}) : found.length > 100 ? T("q_many", {n: 100, m: found.length}) : T("q_some", {n: found.length})), hits(found, terms));
  };
  input.addEventListener("input", run); run();
}
function settingsPage() {
  rail("settings"); document.title = `${T("settings")} · ${index.brand}`;
  const set = (key, options) => choices(T(key === "theme" ? "look" : key), options, my[key], v => { keep({[key]: v}); dress(); settingsPage(); }, "wide");
  const field = (name, body) => h("fieldset", null, h("legend", null, T(name)), body);
  const file = h("input", {type: "file", accept: "application/json,.json", hidden: true, onchange: async () => {
    try {
      const d = JSON.parse(await file.files[0].text()), good = {};
      if (d.app !== "factpack") throw 0;
      for (const k of Object.keys(blank)) if (typeof d[k] === typeof blank[k] && Array.isArray(d[k]) === Array.isArray(blank[k])) good[k] = d[k];
      await choose(good); dress(); settingsPage(); say(T("imp_ok"));
    } catch { say(T("imp_bad")); }
  }});
  show(h("h1", null, T("settings")),
    field("look", set("theme", [["auto", T("auto")], ["light", T("light")], ["dark", T("dark")]])),
    field("size", set("size", T_list("sizes").map((n, i) => [i + 1, n]))),
    field("face", set("face", [["sans", T("sans")], ["serif", T("serif")]])),
    field("lang", set("lang", [["", T("auto")], ["en", "English"], ["zh", "中文"]])),
    field("data", [h("p", {class: "lead"}, T("data_lead")), h("div", {class: "buttons"}, h("button", {class: "button quiet", type: "button", onclick: () => {
      const a = h("a", {href: URL.createObjectURL(new Blob([JSON.stringify({app: "factpack", ...my})], {type: "application/json"})), download: "factpack-choices.json"});
      a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    }}, T("exp")), h("button", {class: "button quiet", type: "button", onclick: () => file.click()}, T("imp")), file)]),
    matchMedia("(hover: hover)").matches && field("keys", h("dl", {class: "pairs keys"}, T_list("k").map(([k, what]) => h("div", null, h("dt", null, k.split(" ").map(x => [h("kbd", null, x), " "])), h("dd", null, what))))),
    h("p", {class: "count"}, T("about", {v: index.engine})));
}
const T_list = key => TEXT[lang][key];

// ------------------------------------------------------------------ reading progress

let watcher = null;
function stopWatching() { if (watcher) watcher.disconnect(); watcher = null; }
function mark(day, id) {
  const list = my.read[day] || [];
  if (list.includes(id)) return;
  const read = {...my.read, [day]: [...list, id]};
  for (const d of Object.keys(read).sort().slice(0, -30)) delete read[d];
  keep({read});
}
function watch(day) {  // a story counts as read once its end has been on screen and then left it at the top
  watcher = new IntersectionObserver(es => { for (const e of es) if (!e.isIntersecting && e.boundingClientRect.bottom < 80) mark(day, e.target.dataset.id); });
  $$(".story").forEach(s => watcher.observe(s));
}

// ------------------------------------------------------------------ listening: the device's own voice, nothing sent anywhere

const voice = {queue: [], at: 0, on: false, run: 0};
function listen() {
  if (!("speechSynthesis" in window)) return;
  const {ed, cards, kind, day} = page;
  if (!ed) return;
  const full = c => [c.title, (c.body || []).map(p => p[0]).join("") || c.lede, c.why && `${T("why")} ${c.why}`].filter(Boolean).join(lang === "zh" ? "。" : ". ");
  voice.queue = kind === "story" ? [[cards[0].id, cards[0].title, full(cards[0])]]
    : !$(".story") ? ed.short.map(g => { const c = ed.cards.find(x => x.id === g.id); return [c.id, c.title, `${c.title}. ${g.line}`]; })
    : $$(".story").map(s => ed.cards.find(c => c.id === s.dataset.id)).map(c => [c.id, c.title, full(c)]);
  if (kind === "edition") voice.queue.unshift(["", longDay(day), `${longDay(day)}. ${ed.theme}`]);
  voice.at = 0; speak();
}
function speak() {
  const run = ++voice.run, item = voice.queue[voice.at];
  speechSynthesis.cancel();
  $$(".now").forEach(x => x.classList.remove("now"));
  if (!item) return hush();
  voice.on = true;
  const el = item[0] && $(`[data-id="${CSS.escape(item[0])}"]`);
  if (el) { el.classList.add("now"); if (page.kind === "edition") el.scrollIntoView({block: "center"}); }
  // short pieces: some browsers stop in the middle of a long one
  const parts = item[2].match(/[^。！？.!?；;]+[。！？.!?；;]*/g) || [item[2]];
  parts.forEach((p, i) => {
    const u = new SpeechSynthesisUtterance(p);
    u.lang = index.language === "zh" ? "zh-CN" : "en-US"; u.rate = my.rate;
    if (i === parts.length - 1) u.onend = () => { if (run === voice.run && voice.on) { voice.at++; speak(); } };
    speechSynthesis.speak(u);
  });
  player();
}
function hush() { voice.on = false; voice.run++; voice.queue = []; if ("speechSynthesis" in window) speechSynthesis.cancel(); $("#player").hidden = true; $$(".now").forEach(x => x.classList.remove("now")); }
function player() {
  const b = (name, fn, ...kids) => h("button", {type: "button", "aria-label": T(name), title: T(name), onclick: fn}, kids.length ? kids : icon(name === "stop" ? "close" : name));
  $("#player").replaceChildren(h("p", null, voice.queue[voice.at][1]),
    b("speed", () => { const r = [1, 1.25, 1.5, 2, .8]; keep({rate: r[(r.indexOf(my.rate) + 1) % r.length]}); voice.on = true; speak(); }, `${my.rate}×`),
    voice.on ? b("pause", () => { voice.on = false; speechSynthesis.pause(); player(); }) : b("play", () => { voice.on = true; speechSynthesis.resume(); player(); }),
    voice.queue.length > 1 && b("skipto", () => { voice.at++; speechSynthesis.resume(); speak(); }) || "", b("stop", hush));
  $("#player").hidden = false;
}

// ------------------------------------------------------------------ moving around

let here = "";
async function route() {
  closeNote();
  const [, kind, a, b] = location.hash.split("/").map(x => { try { return decodeURIComponent(x); } catch { return x; } });
  const back = scrolls[location.hash];
  if (here && here !== location.hash) { page = {from: here, reveal: page.reveal}; }
  here = location.hash;
  if (!index.days.length) { rail("today"); if (kind !== "settings") return show(h("h1", null, T("none")), h("p", {class: "lead"}, T("none_lead"))); }
  page.kind = {following: "following"}[kind] || kind;
  if (kind === "d" && /^\d{4}-\d\d-\d\d$/.test(a || "")) await (b ? storyPage(a, b) : editionPage(a));
  else if (kind === "following") await followingPage();
  else if (kind === "saved") savedPage();
  else if (kind === "search") await searchPage(a || "");
  else if (kind === "settings") settingsPage();
  else await editionPage(index.days[0].day);
  if (kind !== "search") scrollTo(0, back || 0);
}
addEventListener("scroll", () => { if (here === location.hash) scrolls[here] = scrollY; }, {passive: true});
addEventListener("hashchange", () => { if (voice.on || voice.queue.length) hush(); route(); });

addEventListener("keydown", e => {
  if (e.metaKey || e.ctrlKey || e.altKey || !index) return;
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) { if (e.key === "Escape") e.target.blur(); return; }
  const list = $$(".story, .brief li, .hits li"), at = list.findIndex(x => x.contains(document.activeElement)), item = list[at] || $(".whole");
  const jump = i => { const x = list[Math.max(0, Math.min(list.length - 1, i))]; if (x) { $("h3 a, a", x.querySelector("h3") ? x.querySelector("h3") : x).focus({preventScroll: true}); x.scrollIntoView({block: "start"}); } };
  const days = index.days.map(d => d.day), i = days.indexOf(page.day);
  const act = {
    j: () => jump(at < 0 ? list.findIndex(x => x.getBoundingClientRect().top > 60) : at + 1), k: () => jump(at < 0 ? 0 : at - 1),
    s: () => item && $("[data-save]", item) && $("[data-save]", item).click(),
    e: () => { const f = item ? $$(".fact", item) : [], o = f.findIndex(x => x.classList.contains("open")); if (o >= 0 && o === f.length - 1) closeNote(); else if (f[o + 1]) $(".tick", f[o + 1]).click(); },
    1: () => len(0), 2: () => len(1), 3: () => len(2), l: () => voice.queue.length ? hush() : listen(), "/": () => location.hash = "#/search", "?": () => location.hash = "#/settings",
    "[": () => days[i + 1] && (location.hash = `#/d/${days[i + 1]}`), "]": () => days[i - 1] && (location.hash = `#/d/${days[i - 1]}`),
    Escape: () => { if ($(".note")) closeNote(); else if (page.kind === "story") location.hash = `#/d/${page.day}`; },
  }[e.key];
  const len = n => { if (page.kind === "edition") { keep({len: n}); editionPage(page.day); } };
  if (act) { e.preventDefault(); act(); }
});

let checkedAt = 0;
async function load() {
  const r = await fetch("data/index.json");
  if (!r.ok) throw new Error(r.status);
  const next = await r.json(), changed = !index || JSON.stringify(next.days) !== JSON.stringify(index.days);
  index = next; checkedAt = Date.now();
  if (changed) files.clear();
  return changed;
}
addEventListener("visibilitychange", async () => {  // a phone keeps the page for days: look for a new edition on return
  if (document.hidden || Date.now() - checkedAt < 300000) return;
  try { if (await load() && !page.from && !/^#\/(d|s)/.test(location.hash)) route(); } catch { /* offline */ }
});

(async () => {
  dress();
  try { await load(); } catch { index = {brand: "FactPack", engine: "", language: my.lang || "en", sections: [], days: [], names: []}; }
  dress();
  $("#skip").textContent = T("skip"); $("#skip").addEventListener("click", e => { e.preventDefault(); main.focus(); });
  try {
    const r = !index.static && await fetch("api/interests");
    if (r && r.ok && /json/.test(r.headers.get("content-type") || "")) { linked = true; keep(await r.json()); }
  } catch { /* offline */ }
  await route();
  if ("serviceWorker" in navigator && isSecureContext) navigator.serviceWorker.register("sw.js").catch(() => {});
  if (index.days.length) setTimeout(() => { index.days.slice(0, 7).forEach(d => get("days/" + d.day).catch(() => {})); get("search").catch(() => {}); get("stories").catch(() => {}); }, 1500);
})();
