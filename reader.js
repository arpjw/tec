import * as pdfjs from "https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/pdf.min.mjs";

pdfjs.GlobalWorkerOptions.workerSrc = "https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/pdf.worker.min.mjs";

const reader = document.getElementById("reader");
const src = reader.dataset.src;

function fallback() {
  reader.innerHTML = `<iframe class="reader__frame" src="${src}#view=FitH" title="The Epistemic Century (PDF)"></iframe>`;
}

async function renderPage(page, holder) {
  const base = page.getViewport({ scale: 1 });
  const scale = (holder.clientWidth / base.width) * Math.min(window.devicePixelRatio || 1, 2.5);
  const viewport = page.getViewport({ scale });
  const canvas = document.createElement("canvas");
  canvas.width = Math.floor(viewport.width);
  canvas.height = Math.floor(viewport.height);
  holder.replaceChildren(canvas);
  await page.render({ canvasContext: canvas.getContext("2d"), viewport }).promise;

  const cssViewport = page.getViewport({ scale: holder.clientWidth / base.width });
  const text = document.createElement("div");
  text.className = "textLayer";
  text.style.setProperty("--scale-factor", cssViewport.scale);
  holder.append(text);
  await new pdfjs.TextLayer({ textContentSource: page.streamTextContent(), container: text, viewport: cssViewport }).render();

  const links = document.createElement("div");
  links.className = "annotationLayer";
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
        const index = await doc.getPageIndex(dest[0]);
        reader.children[index]?.scrollIntoView({ behavior: "smooth" });
      });
    }
    links.append(link);
  }
  holder.append(links);
}

let doc;
try {
  doc = await pdfjs.getDocument(src).promise;
  const holders = [];
  for (let i = 1; i <= doc.numPages; i++) {
    const holder = document.createElement("div");
    holder.className = "reader__page";
    holder.dataset.page = i;
    holders.push(holder);
  }
  reader.replaceChildren(...holders);

  const rendered = new Map();
  const render = (holder) => {
    const n = Number(holder.dataset.page);
    if (!rendered.has(n)) rendered.set(n, doc.getPage(n).then((p) => renderPage(p, holder)));
  };
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) render(e.target);
  }, { rootMargin: "1200px 0px" });
  holders.forEach((h) => io.observe(h));

  let width = reader.clientWidth;
  addEventListener("resize", () => {
    if (Math.abs(reader.clientWidth - width) < 40) return;
    width = reader.clientWidth;
    rendered.clear();
    holders.forEach((h) => { io.unobserve(h); io.observe(h); });
  });
} catch (err) {
  console.error(err);
  fallback();
}
