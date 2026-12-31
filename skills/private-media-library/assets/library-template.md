---
media_library: true
media_quark_folders: []
---

# 🎬 我的私人影音库

## 已收藏

```dataviewjs
const markdown = (await dv.io.load(dv.current().file.path))?.replace(/\r\n/g, "\n");
const collectedSection = markdown?.split(/^## 已收藏\s*$/m)[1]?.split(/^## /m)[0] ?? "";
const collectionData = collectedSection.match(/^> %% media-catalog:start %%[ 	]*\n([\s\S]*?)^> %% media-catalog:end %%[ 	]*$/m)?.[1] ?? "";
const records = collectionData.split("\n")
  .filter(line => /^>\s*\|/.test(line))
  .map(line => line.trim().replace(/^>\s*\|/, "").replace(/\|$/, "").split(/(?<!\\)\|/).map(cell => cell.trim().replace(/\\\|/g, "|")))
  .filter(cells => cells.length === 6 && (/^\d{4}/.test(cells[2]) || cells[2] === "待核"));

const cardsData = collectedSection.match(/^> %% media-cards:start %%\n> ```json\n> ([^\n]*)\n> ```\n> %% media-cards:end %%$/m)?.[1];
let cardDetails = {};
if (cardsData) {
  try {
    const parsed = JSON.parse(cardsData);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) throw new TypeError();
    cardDetails = parsed;
  }
  catch { dv.paragraph("卡片资料暂时无法读取，仍可查看收藏原表。"); }
}
const detailKey = (english, year) => english + "|" + year;
const cardCategories = detail => {
  const categories = Array.isArray(detail?.categories) ? detail.categories.filter(
    name => typeof name === "string" && name.trim()
  ) : [];
  return categories.length ? categories : ["未分类"];
};
const airingDate = detail => {
  const value = detail?.latest?.date;
  return typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value) ? value : "";
};
const directoryLink = /^https:\/\/pan\.quark\.cn\/open\/v1\/oauth\/agent#\/skill-sub-file-list\?fid=(?:[A-Za-z0-9_~|-]|%7[Cc])+$/;

const displayOrder = [...records].sort((a, b) => {
  const left = airingDate(cardDetails[detailKey(a[1], a[2])]);
  const right = airingDate(cardDetails[detailKey(b[1], b[2])]);
  return right.localeCompare(left);
});

const config = dv.current();
const sourceNames = Array.from(config.media_quark_folders ?? []).flatMap(path => {
  if (typeof path !== "string") return [];
  const alias = config.media_quark_categories?.[path];
  const name = typeof alias === "string" && alias.trim() ? alias.trim() : path.split("/").filter(Boolean).at(-1);
  return name ? [name] : [];
});
const populatedNames = records.flatMap(([, english, year]) => cardCategories(cardDetails[detailKey(english, year)]));
const categories = [...new Set([...sourceNames, ...populatedNames])].sort((a, b) => a.localeCompare(b, "zh"));
const filters = categories.some(name => name !== "未分类") ? dv.el("div", "", { cls: "private-media-filters" }) : null;
if (filters) {
  filters.replaceChildren();
  filters.setAttribute("role", "group");
  filters.setAttribute("aria-label", "收藏分类");
  Object.assign(filters.style, { display: "flex", gap: "8px", flexWrap: "wrap" });
}
const gallery = dv.el("div", "", { cls: "private-media-gallery" });
gallery.replaceChildren();
Object.assign(gallery.style, {
  display: "grid",
  gridTemplateColumns: "repeat(auto-fill, minmax(min(44%, 176px), 1fr))",
  gap: "clamp(10px, 2vw, 18px)",
  margin: "16px 0 22px",
});
gallery.setAttribute("aria-label", "影音收藏海报墙");
const rendered = [];

for (const [title, english, year, seasons, note, posterCell] of displayOrder) {
  const card = document.createElement("article");
  Object.assign(card.style, {
    minWidth: "0", overflow: "hidden", borderRadius: "10px",
    background: "var(--background-secondary)", border: "1px solid var(--background-modifier-border)"
  });
  card.title = [english, note].filter(Boolean).join(" · ");
  const frame = document.createElement("div");
  Object.assign(frame.style, {
    aspectRatio: "2 / 3", position: "relative", display: "grid", placeItems: "center",
    background: "linear-gradient(155deg, #324f4d, #1b262e)", color: "#f4e7cf",
    textAlign: "center", padding: "12px", overflow: "hidden"
  });
  frame.textContent = title;
  const posterUrl = posterCell.match(/^\[海报\]\((https:\/\/[^\s)]+)\)$/)?.[1];
  if (posterUrl) {
    const poster = document.createElement("img");
    poster.alt = title + "海报";
    poster.loading = "lazy";
    poster.decoding = "async";
    poster.referrerPolicy = "no-referrer";
    Object.assign(poster.style, {
      position: "absolute", inset: "0", width: "100%", height: "100%",
      maxWidth: "none", objectFit: "cover", margin: "0", borderRadius: "0"
    });
    poster.addEventListener("error", () => poster.remove(), { once: true });
    poster.src = posterUrl;
    frame.append(poster);
  }
  const caption = document.createElement("div");
  Object.assign(caption.style, { padding: "10px 11px 12px", lineHeight: "1.4" });
  const label = document.createElement("strong");
  label.textContent = title;
  label.style.display = "block";
  const meta = document.createElement("div");
  meta.textContent = year + " · 已收藏 " + seasons;
  Object.assign(meta.style, {
    color: "var(--text-muted)", fontSize: "0.78em", marginTop: "5px", overflowWrap: "anywhere"
  });
  caption.append(label, meta);
  if (english && english !== title) {
    const subtitle = document.createElement("div");
    subtitle.textContent = english;
    Object.assign(subtitle.style, { color: "var(--text-muted)", fontSize: "0.78em", marginTop: "4px" });
    caption.append(subtitle);
  }
  const detail = cardDetails[detailKey(english, year)];
  if (airingDate(detail) && typeof detail.latest.label === "string") {
    const update = document.createElement("div");
    const episode = document.createElement("strong");
    episode.textContent = detail.latest.label + " · " + detail.latest.date;
    update.append("更新至：", episode);
    Object.assign(update.style, { fontSize: "0.82em", marginTop: "8px" });
    caption.append(update);
  }
  if (typeof detail?.summary === "string" && detail.summary) {
    const description = document.createElement("div");
    description.textContent = detail.summary;
    Object.assign(description.style, { color: "var(--text-muted)", fontSize: "0.85em", marginTop: "8px" });
    caption.append(description);
  }
  if (typeof detail?.link === "string" && directoryLink.test(detail.link)) {
    const link = document.createElement("a");
    link.className = "external-link";
    link.href = detail.link;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = "在夸克打开";
    link.setAttribute("aria-label", "在夸克打开《" + title + "》");
    Object.assign(link.style, { display: "inline-flex", alignItems: "center", minHeight: "44px", marginTop: "4px" });
    caption.append(link);
  }
  card.append(frame, caption);
  gallery.append(card);
  rendered.push({ card, categories: cardCategories(detail) });
}
if (filters) {
  const buttons = new Map();
  const select = category => {
    for (const [value, button] of buttons) {
      button.setAttribute("aria-pressed", String(value === category));
      button.style.fontWeight = value === category ? "700" : "";
    }
    for (const item of rendered) item.card.hidden = category !== null && !item.categories.includes(category);
  };
  for (const category of [null, ...categories]) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = category ?? "所有收藏";
    button.style.minHeight = "36px";
    button.addEventListener("click", () => select(category));
    buttons.set(category, button);
    filters.append(button);
  }
  select(null);
}
if (!records.length) {
  gallery.textContent = collectionData
    ? "还没有收藏，首次同步后会显示海报。"
    : "收藏数据暂时无法读取，请展开下方原表。";
}
```

> [!note]- 收藏原表
> %% media-catalog:start %%
>
> | 中文名 | 英文名 | 首播年份 | 已收藏 | 核对备注 | 海报 |
> | --- | --- | --- | --- | --- | --- |
>
> %% media-catalog:end %%

> [!note]- 卡片资料
> %% media-cards:start %%
> ```json
> {}
> ```
> %% media-cards:end %%
