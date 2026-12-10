// Versão em inglês da ferramenta de vendas: troca, no código da cópia de trabalho, cada texto pt-BR pelo do dicionário
// (copiloto_en.json, { "pt": "en" }). A troca é por nó da AST (literal, template, texto JSX), igual em todo o código,
// então comparação e chave de lookup continuam batendo. Rodado pelo build_copiloto.py; não toca no projeto original.
// Uso: node copiloto_i18n.cjs <pasta-de-trabalho> <dicionario.json>
const path = require("path"), fs = require("fs");
const work = process.argv[2], dict = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const ts = require(path.join(work, "node_modules", "typescript"));

const files = [];
(function walk(d) {
  for (const f of fs.readdirSync(d)) {
    if (/^(node_modules|dist|dist-en|\.git|public|docs)$/.test(f)) continue;
    const p = path.join(d, f);
    if (fs.statSync(p).isDirectory()) walk(p); else if (/\.tsx?$/.test(f)) files.push(p);
  }
})(work);

const has = (s) => Object.prototype.hasOwnProperty.call(dict, s);
const PT = /[ãõçáéíóúâêôà]|\b(de|da|do|para|com|não|uma?|seu|sua|dos|das)\b/i;
const tr = (s) => { if (has(s)) return dict[s] !== s ? dict[s] : null; if (PT.test(s) && /\s/.test(s.trim())) missing.add(s); return null; };
const tplEsc = (s) => s.replace(/\\/g, "\\\\").replace(/`/g, "\\`").replace(/\$\{/g, "\\${");
let total = 0, missing = new Set();

for (const file of files) {
  const src = fs.readFileSync(file, "utf8");
  const sf = ts.createSourceFile(file, src, ts.ScriptTarget.Latest, true, file.endsWith("x") ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
  const edits = [];
  const inImport = (n) => { for (let p = n.parent; p; p = p.parent) if (ts.isImportDeclaration(p) || ts.isExportDeclaration(p) || ts.isExternalModuleReference(p)) return true; return false; };
  (function visit(node) {
    if (ts.isJsxText(node)) {
      const raw = node.getText(), t = raw.replace(/\s+/g, " ").trim(), en = t ? tr(t) : null;
      if (en !== null) {
        const lead = raw.match(/^\s*/)[0], trail = raw.match(/\s*$/)[0];
        const body = /[{}<>]/.test(en) ? "{" + JSON.stringify(en) + "}" : en;
        edits.push([node.getStart(), node.getEnd(), lead + body + trail]);
      }
    } else if ((ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) && !inImport(node)) {
      if (node.text === "pt-BR") { edits.push([node.getStart(), node.getEnd(), '"en-US"']); }
      else {
        // palavra solta em minúsculas (telemetria, eventos) em literal é chave de código: só se troca no texto JSX
        const en = /^[a-z0-9_\-\/.:#?=&%]+$/.test(node.text) ? null : tr(node.text);
        if (en !== null) {
          const jsxAttr = node.parent && ts.isJsxAttribute(node.parent);
          edits.push([node.getStart(), node.getEnd(), jsxAttr ? "{" + JSON.stringify(en) + "}" : JSON.stringify(en)]);
        }
      }
    } else if (ts.isTemplateExpression(node)) {
      let key = node.head.text; node.templateSpans.forEach((sp, i) => { key += "${" + i + "}" + sp.literal.text; });
      const en = tr(key);
      if (en !== null) {
        const exprs = node.templateSpans.map((sp) => sp.expression.getText());
        const parts = en.split(/\$\{(\d+)\}/);
        let out = "`";
        parts.forEach((p, i) => { out += i % 2 ? "${" + exprs[+p] + "}" : tplEsc(p); });
        edits.push([node.getStart(), node.getEnd(), out + "`"]);
        return;
      }
    }
    ts.forEachChild(node, visit);
  })(sf);
  if (!edits.length) continue;
  edits.sort((a, b) => b[0] - a[0]);
  let s = src;
  for (const [a, b, r] of edits) s = s.slice(0, a) + r + s.slice(b);
  fs.writeFileSync(file, s, "utf8");
  total += edits.length;
}

// página: idioma e título
const idx = path.join(work, "index.html");
let h = fs.readFileSync(idx, "utf8");
h = h.replace(/<html lang="pt-BR">/, '<html lang="en">');
h = h.replace(/<title>([^<]*)<\/title>/, (m, t) => "<title>" + (tr(t.trim()) || "Cobli sales tool") + "</title>");
fs.writeFileSync(idx, h, "utf8");
console.log("copiloto EN:", total, "trocas em", files.length, "arquivos");
if (missing.size) console.log("fora do dicionário (ficam em português):", missing.size, "\n  " + [...missing].slice(0, 25).join("\n  "));
