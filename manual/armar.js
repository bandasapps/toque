// Arma los Word (y PDF) de GUIA-RAPIDA.md y MANUAL-DE-USO.md, con y sin Administrador. Los archivos no se suben al repo.
//   node manual/armar.js <carpeta de salida>      (usa docx, LibreOffice y pdftotext)
// Convenciones de los .md: <!-- admin --> … <!-- /admin --> y las filas con <!--adm--> van solo en la versión con Administrador;
// <img align="right"> … <br clear="all"> = pantalla al lado del texto; <p align="center"> = fila de pantallas con epígrafe (alt).
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process"), X = require("docx");
const DIR = __dirname, OUT = path.resolve(process.argv[2] || "."), SOFFICE = "/mnt/skills/public/docx/scripts/office/soffice.py";
const VER = (fs.readFileSync(DIR + "/../index.html", "utf8").match(/app-version" content="([^"]+)/) || [])[1];
const F = "Calibri", NAR = "B84A16", GR = "6B6259", TX = "26211D", W = 9638;
const MARCO = { style: X.BorderStyle.NONE, size: 0, color: "FFFFFF" }, SIN = { top: MARCO, bottom: MARCO, left: MARCO, right: MARCO, insideHorizontal: MARCO, insideVertical: MARCO };
const dim = f => { const b = fs.readFileSync(f); if (b[0] === 0x89) return [b.readUInt32BE(16), b.readUInt32BE(20)]; let i = 2; while (i < b.length) { const m = b[i + 1], l = b.readUInt16BE(i + 2); if (m >= 0xc0 && m <= 0xc3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + l; } };
const img = (src, alt, w, hmax) => { const f = path.join(DIR, src); let [a, b] = dim(f), h = w * b / a; if (h > hmax) { w = w * hmax / h; h = hmax; } return new X.ImageRun({ type: src.endsWith("png") ? "png" : "jpg", data: fs.readFileSync(f), transformation: { width: Math.round(w), height: Math.round(h) }, altText: { name: path.basename(src), title: alt, description: alt } }); };
function runs(t, o = {}) {
  const r = [];
  t.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/).filter(Boolean).forEach(p => {
    const b = p.startsWith("**"), i = !b && p.length > 2 && p.startsWith("*") && p.endsWith("*"), s = b ? p.slice(2, -2) : i ? p.slice(1, -1) : p, e = { ...o, ...(b ? { bold: true } : {}), ...(i ? { italics: true } : {}) };
    s.split(/(https:\/\/[^\s*]+[^\s*.,])/).filter(Boolean).forEach(q => r.push(q.startsWith("https://") ? new X.ExternalHyperlink({ link: q, children: [new X.TextRun({ text: q, ...e, color: "1565B8", underline: {} })] }) : new X.TextRun({ text: q, ...e })));
  });
  return r;
}
function armar(md, op, pags) {
  const guia = op.guia, IM = guia ? 165 : 182, HM = guia ? 350 : 392, num = [], tit = [];
  let L = fs.readFileSync(path.join(DIR, md), "utf8");
  L = op.admin ? L.replace(/<!-- \/?admin -->\n/g, "") : L.replace(/<!-- admin -->[\s\S]*?<!-- \/admin -->\n?/g, "").replace(/^.*<!--adm-->.*\n/gm, "");
  L = L.replace(/ ?<!--adm-->/g, "").replace(/\n{3,}/g, "\n\n").split("\n");
  const celda = (ch, w, x = {}) => new X.TableCell({ children: ch, width: { size: w, type: X.WidthType.DXA }, ...x });
  const P = (t, x = {}) => new X.Paragraph({ children: runs(t), spacing: { after: 110, line: 269 }, ...x });
  function tabla(fil, an) {
    const n = fil[0].length, pes = [...Array(n).keys()].map(c => Math.min(60, Math.max(11, ...fil.map(f => f[c].replace(/\*/g, "").length)))), tot = pes.reduce((a, b) => a + b), w = pes.map(p => Math.floor(an * p / tot)); w[n - 1] += an - w.reduce((a, b) => a + b);
    const bd = { style: X.BorderStyle.SINGLE, size: 4, color: "DDD3C8" };
    return new X.Table({ width: { size: an, type: X.WidthType.DXA }, columnWidths: w, borders: { top: bd, bottom: bd, left: bd, right: bd, insideHorizontal: bd, insideVertical: bd },
      rows: fil.map((f, i) => new X.TableRow({ cantSplit: true, tableHeader: !i, children: f.map((c, k) => celda([new X.Paragraph({ children: runs(c, i ? {} : { bold: true, color: "FFFFFF" }), spacing: { before: 40, after: 40 }, keepNext: i < fil.length - 1 && fil.length < 13 })], w[k], { margins: { top: 40, bottom: 40, left: 110, right: 110 }, ...(i ? (i % 2 ? {} : { shading: { type: X.ShadingType.CLEAR, fill: "FBF6F0", color: "auto" } }) : { shading: { type: X.ShadingType.CLEAR, fill: "3A302A", color: "auto" } }) })) })) });
  }
  function bloque(ls, an) {
    const S = []; let i = 0, lista = null;
    while (i < ls.length) {
      const l = ls[i]; let m;
      if (!l.trim()) { i++; continue; }
      if ((m = l.match(/^(#{2,3}) (.*)/))) {
        const n1 = m[1].length === 2, id = "t" + tit.length; tit.push({ n: n1 ? 1 : 2, t: m[2], id });
        S.push(new X.Paragraph({ heading: n1 ? X.HeadingLevel.HEADING_1 : X.HeadingLevel.HEADING_2, keepNext: true, pageBreakBefore: !guia && n1 && op.salto.test(m[2]), children: [new X.Bookmark({ id, children: [new X.TextRun(m[2])] })] })); lista = null; i++; continue;
      }
      if (l.startsWith("<p align")) {
        const im = [...l.matchAll(/width="(\d+)" src="([^"]+)" alt="([^"]+)"/g)], n = im.length, ancha = +im[0][1] > 300, c = Math.floor(an / n);
        S.push(new X.Table({ width: { size: c * n, type: X.WidthType.DXA }, columnWidths: Array(n).fill(c), borders: SIN, rows: [new X.TableRow({ cantSplit: true, children: im.map(q => celda([
          new X.Paragraph({ alignment: X.AlignmentType.CENTER, keepNext: true, spacing: { before: 60, after: 50 }, children: [img(q[2], q[3], ancha ? 440 : IM, HM)] }),
          new X.Paragraph({ alignment: X.AlignmentType.CENTER, spacing: { after: 100 }, children: [new X.TextRun({ text: q[3], italics: true, size: 18, color: GR })] })], c, { verticalAlign: X.VerticalAlign.TOP, borders: SIN })) })] })); lista = null; i++; continue;
      }
      if (l.startsWith("<img align")) {
        const q = l.match(/src="([^"]+)" alt="([^"]+)"/); let j = i + 1; while (j < ls.length && !ls[j].startsWith("<br clear")) j++;
        const c1 = Math.round((IM + 14) * 15), c2 = an - c1;
        S.push(new X.Table({ width: { size: an, type: X.WidthType.DXA }, columnWidths: [c1, c2], borders: SIN, rows: [new X.TableRow({ cantSplit: true, children: [
          celda([new X.Paragraph({ spacing: { before: 60, after: 60 }, children: [img(q[1], q[2], IM, HM)] })], c1, { borders: SIN, margins: { left: 0, right: 100 } }),
          celda(bloque(ls.slice(i + 1, j), c2 - 160), c2, { borders: SIN, margins: { left: 160, right: 0 } })] })] }), new X.Paragraph({ spacing: { after: 40, line: 120, lineRule: X.LineRuleType.EXACT }, children: [] })); lista = null; i = j + 1; continue;
      }
      if (l.startsWith("<br")) { i++; continue; }
      if (l.startsWith("|")) { const f = []; while (i < ls.length && ls[i].startsWith("|")) { if (!/^\|[-| ]+\|$/.test(ls[i])) f.push(ls[i].slice(1, -1).split("|").map(x => x.trim())); i++; } S.push(tabla(f, an), new X.Paragraph({ spacing: { after: 60 }, children: [] })); lista = null; continue; }
      if (l.startsWith("> ")) {
        const cs = /Consejo/.test(l), c = cs ? "2E7D4F" : NAR;
        S.push(new X.Paragraph({ children: runs(l.slice(2)), keepLines: true, spacing: { before: 100, after: 140, line: 262 }, indent: { left: 140, right: 100 }, shading: { type: X.ShadingType.CLEAR, fill: cs ? "EEF6F0" : "FCF0E8", color: "auto" }, border: { left: { style: X.BorderStyle.SINGLE, size: 24, color: c, space: 7 } } })); lista = null; i++; continue;
      }
      if ((m = l.match(/^(\d+)\. (.*)/))) {
        if (!lista) { lista = "n" + num.length; num.push({ reference: lista, levels: [{ level: 0, start: +m[1], format: X.LevelFormat.DECIMAL, text: "%1.", alignment: X.AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 400 } }, run: { bold: true, color: NAR } } }] }); }
        S.push(P(m[2], { numbering: { reference: lista, level: 0 }, spacing: { after: 70, line: 264 } })); i++; continue;
      }
      if (l.startsWith("- ")) { S.push(P(l.slice(2), { numbering: { reference: "vin", level: 0 }, spacing: { after: 70, line: 264 } })); i++; continue; }
      const sig = ls.slice(i + 1).find(x => x.trim()); S.push(P(l, /^([-|]|\d+\.|<p)/.test(sig || "") ? { keepNext: true } : {})); lista = null; i++;
    }
    return S.length ? S : [P("")];
  }
  const t0 = L[0].replace("# ", ""), cuerpo = bloque(L.slice(1), W), hoy = new Date().toLocaleDateString("es-AR"), sub = op.admin ? "Incluye las funciones de Administrador" : "Para bandas y visitantes";
  const nom = guia ? "Guía rápida de uso" : "Manual de uso", datos = `${sub} · App ${VER} · ${hoy}`;
  const cab = guia ? [new X.Paragraph({ children: [img("../marca/toque-logo-completo.png", "Logo de toque", 130, 100)], spacing: { after: 60 } }), new X.Paragraph({ heading: X.HeadingLevel.TITLE, spacing: { before: 0, after: 40 }, children: [new X.TextRun(nom)] }), new X.Paragraph({ spacing: { after: 160 }, children: [new X.TextRun({ text: datos, color: GR })] })]
    : [new X.Paragraph({ alignment: X.AlignmentType.CENTER, spacing: { before: 2600, after: 500 }, children: [img("../marca/toque-logo-completo.png", "Logo de toque", 330, 260)] }), new X.Paragraph({ heading: X.HeadingLevel.TITLE, alignment: X.AlignmentType.CENTER, children: [new X.TextRun(nom)] }),
      new X.Paragraph({ alignment: X.AlignmentType.CENTER, spacing: { after: 80 }, children: [new X.TextRun({ text: "Paso a paso, con pantallas", size: 28, color: GR })] }), new X.Paragraph({ alignment: X.AlignmentType.CENTER, children: [new X.TextRun({ text: datos, color: GR })] }),
      new X.Paragraph({ pageBreakBefore: true, spacing: { after: 160 }, children: [new X.TextRun({ text: "Contenido", bold: true, size: 34, color: NAR })] }),
      ...tit.map(x => new X.Paragraph({ spacing: { before: x.n === 1 ? 90 : 0, after: 10 }, indent: { left: x.n === 1 ? 0 : 280 }, tabStops: [{ type: X.TabStopType.RIGHT, position: W, leader: X.LeaderType.DOT }], children: [new X.InternalHyperlink({ anchor: x.id, children: [new X.TextRun({ text: x.t + "\t" + (pags[x.id] || ""), bold: x.n === 1, size: x.n === 1 ? 22 : 20 })] })] })),
      new X.Paragraph({ children: [new X.PageBreak()] })];
  const H = (s, a, b, c) => ({ run: { font: F, size: s, bold: true, color: c }, paragraph: { spacing: { before: a, after: b }, keepNext: true } });
  const doc = new X.Document({ title: "TOQUE · " + nom, creator: "TOQUE", language: { value: "es-AR" },
    styles: { default: { document: { run: { font: F, size: 22, color: TX } }, title: H(guia ? 44 : 60, 0, 120, TX), heading1: H(guia ? 30 : 34, guia ? 220 : 340, 120, NAR), heading2: H(25, 220, 90, TX) } },
    numbering: { config: [{ reference: "vin", levels: [{ level: 0, format: X.LevelFormat.BULLET, text: "•", alignment: X.AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 260 } }, run: { color: NAR } } }] }, ...num] },
    sections: [{ properties: { titlePage: !guia, page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 1000, left: 1134, right: 1134, header: 500, footer: 500 } } },
      footers: { default: new X.Footer({ children: [new X.Paragraph({ tabStops: [{ type: X.TabStopType.RIGHT, position: W }], children: [new X.TextRun({ text: "TOQUE · " + nom + "\t", size: 18, color: GR }), new X.TextRun({ children: [X.PageNumber.CURRENT, " de ", X.PageNumber.TOTAL_PAGES], size: 18, color: GR })] })] }), first: new X.Footer({ children: [new X.Paragraph("")] }) },
      children: [...cab, ...cuerpo] }] });
  return { doc, tit };
}
const DOCS = [["GUIA-RAPIDA.md", "TOQUE-Guia-rapida-Bandas", { guia: true }], ["GUIA-RAPIDA.md", "TOQUE-Guia-rapida-con-Administrador", { guia: true, admin: true }],
  ["MANUAL-DE-USO.md", "TOQUE-Manual-de-uso-Bandas", {}], ["MANUAL-DE-USO.md", "TOQUE-Manual-de-uso-con-Administrador", { admin: true }]];
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  for (const [md, n, op] of DOCS) {
    op.salto = /^(Entrar a TOQUE|Completar tu banda|Buscar bandas|Ver fechas y postularte|Publicar y manejar tu fecha|Difundir el toque|Mejores locales|Tu cuenta y ajustes|Administración|Qué quiero hacer)/; let pags = {}, tit;
    for (let v = 0; v < (op.guia ? 1 : 2); v++) {
      const r = armar(md, op, pags); tit = r.tit; fs.writeFileSync(`${OUT}/${n}.docx`, await X.Packer.toBuffer(r.doc));
      try { execFileSync("zip", ["-d", `${OUT}/${n}.docx`, "*/"], { stdio: "ignore" }); } catch (e) {}
      execFileSync("python3", [SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", OUT, `${OUT}/${n}.docx`], { stdio: "ignore" });
      const pg = execFileSync("pdftotext", ["-layout", `${OUT}/${n}.pdf`, "-"], { maxBuffer: 1e8, stdio: ["ignore", "pipe", "ignore"] }).toString().split("\f").map(p => p.split("\n").map(x => x.trim())); let d = pg.findIndex((p, i) => i > 1 && p.includes(tit[0].t)); pags = {};
      if (!op.guia) for (const t of tit) { let k = d; while (k < pg.length && !pg[k].some(x => x === t.t)) k++; if (k < pg.length) { pags[t.id] = k + 1; d = k; } else console.log("sin página:", t.t); }
      if (v === (op.guia ? 0 : 1)) console.log(n, pg.length - 1, "páginas");
    }
  }
})();
