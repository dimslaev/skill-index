// Prints every comment in the given JS/TS files as JSON lines, using the project's own typescript parser.
// Offsets are in code points, so they index the same text in Python.
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { join } from "node:path";

const load = (from) => { try { return createRequire(from)("typescript"); } catch { return null; } };

// `--stdin PATH` reads PATH's text from stdin: apply checks an edit before writing it.
const stdin = process.argv[2] === "--stdin";
for (const path of process.argv.slice(stdin ? 3 : 2)) {
  const ts = load(path) ?? load(join(process.cwd(), "x.js"));
  if (!ts) { console.error(`skipped ${path}: typescript not installed in this project`); continue; }
  const text = readFileSync(stdin ? 0 : path, "utf8");
  const cp = (pos) => [...text.slice(0, pos)].length;
  // .ts can't be parsed as TSX: `<T>x` casts would read as JSX. Plain .js often holds JSX, so it gets TSX.
  const kind = /\.[cm]?ts$/.test(path) ? ts.ScriptKind.TS : ts.ScriptKind.TSX;
  const sf = ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true, kind);
  const seen = new Map();
  const jsxText = [];
  const emptyJsx = [];
  const add = (ranges) => ranges?.forEach((r) => seen.set(r.pos, r));
  const visit = (node) => {
    if (node.kind === ts.SyntaxKind.JsxText) return jsxText.push([node.pos, node.end]);
    if (node.kind === ts.SyntaxKind.JsxExpression && !node.expression) emptyJsx.push([node.getStart(sf), node.end]);
    add(ts.getLeadingCommentRanges(text, node.getFullStart()));
    add(ts.getTrailingCommentRanges(text, node.getEnd()));
    node.getChildren(sf).forEach(visit);
  };
  visit(sf);
  const codeStart = cp(sf.statements[0]?.getStart(sf) ?? text.length);
  for (const r of [...seen.values()].sort((a, b) => a.pos - b.pos)) {
    // Trivia scanning runs over JSX text too, where // and /* are plain text.
    if (jsxText.some(([s, e]) => r.pos >= s && r.pos < e)) continue;
    const wrap = emptyJsx.find(([s, e]) => r.pos > s && r.end < e);
    console.log(JSON.stringify({ path, start: cp(r.pos), end: cp(r.end), jsx: wrap ? wrap.map(cp) : null, codeStart }));
  }
}
