// Gera atelie-de-papelaria.html: o editor inteiro num arquivo só (estilos, fontes,
// bibliotecas e código embutidos). Abre com dois cliques, sem pasta e sem internet,
// e pode ser enviado para outras pessoas ou publicado em qualquer hospedagem.
//
// Uso (a partir da pasta papelaria/):
//   node tools/build-single-html.mjs

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (rel) => fs.readFileSync(path.join(root, rel), "utf8");

let html = read("index.html");
let styles = 0;
let scripts = 0;

// folhas de estilo locais viram <style>
html = html.replace(/<link rel="stylesheet" href="([^"]+)">/g, (_, href) => {
  styles++;
  return `<style>\n${read(href)}\n</style>`;
});

// scripts locais viram <script> embutido; "</script" dentro do código encerraria a tag
html = html.replace(/<script src="([^"]+)"><\/script>/g, (_, src) => {
  scripts++;
  const code = read(src).replace(/<\/(script)/gi, "<\\/$1");
  return `<script>\n${code}\n</script>`;
});

if (/<link rel="stylesheet"|<script src=/.test(html)) throw new Error("ainda há arquivos externos na página");

const out = path.join(root, "atelie-de-papelaria.html");
fs.writeFileSync(out, html);
console.log(`ok: ${path.basename(out)} · ${styles} estilos e ${scripts} scripts embutidos · ${(Buffer.byteLength(html) / 1048576).toFixed(2)} MB`);
