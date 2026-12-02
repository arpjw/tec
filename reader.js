const reader = document.getElementById("reader");
const holder = document.getElementById("reader-page");
const stage = reader.querySelector(".reader__stage");
const prev = reader.querySelector(".reader__arrow--prev");
const next = reader.querySelector(".reader__arrow--next");
const current = document.getElementById("reader-current");
const total = document.getElementById("reader-total");
const src = reader.dataset.src;

let pdfjs;
let doc;
let loading;
let pageNum = 1;
let renderToken = 0;
const cache = new Map();

function getPage(n) {
  if (!cache.has(n)) cache.set(n, doc.getPage(n));
  return cache.get(n);
}

async function draw(n) {
  const token = ++renderToken;
  const page = await getPage(n);
  const width = holder.clientWidth;
  const base = page.getViewport({ scale: 1 });
  const cssViewport = page.getViewport({ scale: width / base.width });
  const viewport = page.getViewport({ scale: cssViewport.scale * Math.min(window.devicePixelRatio || 1, 2.5) });

  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  canvas.width = Math.floor(viewport.width);
  canvas.height = Math.floor(viewport.height);
  await page.render({ canvasContext: canvas.getContext("2d"), viewport }).promise;
  if (token !== renderToken) return;

  const text = document.createElement("div");
  text.className = "textLayer";
  text.style.setProperty("--scale-factor", cssViewport.scale);
  const links = document.createElement("div");
  links.className = "annotationLayer";
  holder.replaceChildren(canvas, text, links);

  new pdfjs.TextLayer({ textContentSource: page.streamTextContent(), container: text, viewport: cssViewport }).render();

  for (const a of await page.getAnnotations()) {
    if (a.subtype !== "Link" || !(a.url || a.dest)) continue;
    const [x1, y1, x2, y2] = pdfjs.Util.normalizeRect(cssViewport.convertToViewportRectangle(a.rect));
    const link = document.createElement("a");
    Object.assign(link.style, { left: `${x1}px`, top: `${y1}px`, width: `${x2 - x1}px`, height: `${y2 - y1}px` });
    if (a.url) {
      link.href = a.url;
      link.target = "_blank";
      link.rel = "noopener";
    } else {
      link.href = "#";
      link.addEventListener("click", async (e) => {
        e.preventDefault();
        const dest = typeof a.dest === "string" ? await doc.getDestination(a.dest) : a.dest;
        go((await doc.getPageIndex(dest[0])) + 1);
      });
    }
    links.append(link);
  }
}

function go(n) {
  n = Math.max(1, Math.min(doc.numPages, n));
  if (n === pageNum && holder.querySelector("canvas")) return;
  pageNum = n;
  current.textContent = n;
  prev.disabled = n === 1;
  next.disabled = n === doc.numPages;
  draw(n);
  if (stage.getBoundingClientRect().top < 0) stage.scrollIntoView({ block: "start" });
  [n - 1, n + 1].filter((m) => m >= 1 && m <= doc.numPages).forEach(getPage);
}

function inView() {
  const r = reader.getBoundingClientRect();
  return r.bottom > innerHeight * 0.25 && r.top < innerHeight * 0.75;
}

async function load() {
  pdfjs = await import("/vendor/pdfjs/pdf.min.mjs");
  pdfjs.GlobalWorkerOptions.workerSrc = "/vendor/pdfjs/pdf.worker.min.mjs";
  doc = await pdfjs.getDocument(src).promise;
  total.textContent = doc.numPages;
  reader.classList.add("is-ready");

  prev.addEventListener("click", () => go(pageNum - 1));
  next.addEventListener("click", () => go(pageNum + 1));

  addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName)) return;
    if (!inView() && !reader.contains(document.activeElement)) return;
    if (e.key === "ArrowLeft") { e.preventDefault(); go(pageNum - 1); }
    if (e.key === "ArrowRight") { e.preventDefault(); go(pageNum + 1); }
  });

  let touchX = null;
  stage.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
  stage.addEventListener("touchend", (e) => {
    if (touchX === null) return;
    const dx = e.changedTouches[0].clientX - touchX;
    touchX = null;
    if (Math.abs(dx) > 50) go(pageNum + (dx < 0 ? 1 : -1));
  });

  let width = holder.clientWidth;
  new ResizeObserver(() => {
    if (!holder.clientWidth || Math.abs(holder.clientWidth - width) < 8) return;
    width = holder.clientWidth;
    draw(pageNum);
  }).observe(holder);
}

const toggle = document.querySelector("[data-reader-toggle]");
const motion = () => (matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth");

function setOpen(open) {
  reader.hidden = !open;
  if (!toggle) return;
  toggle.setAttribute("aria-expanded", String(open));
  toggle.textContent = open ? "Close reader" : "Open reader";
}

async function open(n = pageNum) {
  setOpen(true);
  reader.scrollIntoView({ behavior: motion(), block: "start" });
  try {
    await (loading ??= load());
    go(n);
  } catch (err) {
    console.error(err);
    reader.innerHTML = `<iframe class="reader__frame" src="${src}#view=FitH" title="The Epistemic Century (PDF)"></iframe>`;
  }
}

toggle?.addEventListener("click", (e) => {
  e.preventDefault();
  if (reader.hidden) open();
  else setOpen(false);
});
document.querySelectorAll("[data-reader-open]").forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); open(); }));
document.querySelectorAll("a[data-page]").forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); open(Number(a.dataset.page)); }));

document.querySelectorAll("[data-copy]").forEach((b) => b.addEventListener("click", async () => {
  await navigator.clipboard.writeText(document.getElementById(b.dataset.copy).textContent.trim());
  b.textContent = "Copied";
  setTimeout(() => { b.textContent = "Copy"; }, 1600);
}));
