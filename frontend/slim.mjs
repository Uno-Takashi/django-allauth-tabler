// Makes the stylesheet of a library fit for this package:
//  - Rules for classes and elements that no template has are dropped.
//  - Its dark rules follow `data-scheme` on <html> or, without it, the system.
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { Features, transform } from 'lightningcss';
import postcss from 'postcss';
import parser from 'postcss-selector-parser';

const DARK = '[data-scheme="dark"]';
const SYSTEM = ':where(html):not([data-scheme])';

// Elements that a form, a text or a project can bring, besides those in the templates
const ELEMENTS =
  'html body a abbr b br button caption code div em fieldset form h1 h2 h3 h4 h5 h6 hr i img input label legend li ol ' +
  'optgroup option p path pre select small span strong sub sup svg table tbody td textarea tfoot th thead tr ul';

// Every class, element and data attribute in the templates, and every word in kit.py, where the classes of the fields are.
export function readVocabulary(folder) {
  const classes = new Set(['errorlist', 'nonfield']);
  const elements = new Set(ELEMENTS.split(' '));
  const data = new Set(['data-scheme']);
  const files = readdirSync(join(folder, 'templates'), { recursive: true }).filter((name) => name.endsWith('.html'));
  for (const name of files) {
    const html = readFileSync(join(folder, 'templates', name), 'utf8').replace(/\{%.*?%\}|\{\{.*?\}\}/gs, ' ');
    for (const [, value] of html.matchAll(/class="([^"]*)"/g)) value.split(/\s+/).forEach((word) => classes.add(word));
    for (const [, element] of html.matchAll(/<([a-z][a-z0-9]*)/g)) elements.add(element);
    for (const [name] of html.matchAll(/data-[\w-]+/g)) data.add(name);
  }
  for (const [, words] of readFileSync(join(folder, 'kit.py'), 'utf8').matchAll(/"([\w\s-]+)"/g))
    words.split(/\s+/).forEach((word) => classes.add(word));
  return { classes, elements, data };
}

const LISTS = new Set([':is', ':where', ':has', ':-webkit-any', ':-moz-any']);

// Whether something on a page can match. Alternatives in `:is()` that cannot are taken out.
function canMatch(selector, vocabulary) {
  for (const node of [...selector.nodes]) {
    if (node.type === 'class' && !vocabulary.classes.has(node.value)) return false;
    if (node.type === 'attribute' && node.attribute.startsWith('data-') && !vocabulary.data.has(node.attribute))
      return false;
    if (node.type === 'tag' && /^[a-z]/i.test(node.value) && !vocabulary.elements.has(node.value.toLowerCase()))
      return false;
    if (node.type === 'pseudo' && LISTS.has(node.value) && node.nodes.length) {
      for (const inner of [...node.nodes]) if (!canMatch(inner, vocabulary)) inner.remove();
      if (!node.nodes.length) return false;
    }
  }
  return true;
}

// `skip`: rules of the library that a kit does not want
function dropUnused(root, vocabulary, skip) {
  root.walkRules((rule) => {
    if (rule.parent.type === 'atrule' && rule.parent.name.endsWith('keyframes')) return;
    const list = parser().astSync(rule.selector);
    for (const selector of [...list.nodes]) if (skip?.test(String(selector)) || !canMatch(selector, vocabulary)) selector.remove();
    if (list.nodes.length) rule.selector = list.toString().trim();
    else rule.remove();
  });
}

// Variables, properties, fonts and animations that only dropped rules used. `own`: the rules of the theme
function dropUnread(root, own) {
  for (let found = true; found; ) {
    found = false;
    const names = new Set(own.match(/--[\w-]+/g));
    root.walkDecls(({ value }) => (value.match(/--[\w-]+/g) ?? []).forEach((name) => names.add(name)));
    root.walkDecls(/^--/, (node) => {
      if (!names.has(node.prop)) found = Boolean(node.remove());
    });
    root.walkAtRules('property', (node) => {
      if (!names.has(node.params)) found = Boolean(node.remove());
    });
    for (let empty = true; empty; ) {
      empty = false;
      root.walk((node) => {
        if (node.nodes && !node.nodes.some(({ type }) => type !== 'comment')) empty = Boolean(node.remove());
      });
    }
  }
  let animated = '';
  root.walkDecls(/^(animation|animation-name|--.*)$/, ({ value }) => (animated += ` ${value}`));
  root.walkAtRules(/keyframes$/, (node) => {
    if (!animated.includes(node.params)) node.remove();
  });
}

// `.dark .card` becomes `[data-scheme="dark"] .card`, and once more for a dark system.
function followScheme(root, { dark = [], light = [] }) {
  root.walkAtRules('media', (media) => {
    if (/^\(prefers-color-scheme:\s*light\)$/.test(media.params)) media.remove();
    if (/^\(prefers-color-scheme:\s*dark\)$/.test(media.params)) media.remove();
  });
  const swap = (text, names, to) => names.reduce((result, name) => result.replaceAll(name, to), text);
  root.walkRules((rule) => {
    if (rule.parent.type === 'atrule' && rule.parent.name.endsWith('keyframes')) return;
    rule.selector = swap(rule.selector, light, ':where(html)');
    if (!dark.some((name) => rule.selector.includes(name))) return;
    const isDark = (selector) => dark.some((name) => selector.includes(name));
    const both = rule.selectors.filter((selector) => !isDark(selector));
    const only = rule.selectors.filter(isDark);
    const system = postcss.atRule({ name: 'media', params: '(prefers-color-scheme: dark)' });
    system.append(rule.clone({ selectors: only.map((selector) => swap(selector, dark, SYSTEM)) }));
    rule.after(system);
    if (both.length) rule.before(rule.clone({ selectors: both }));
    rule.selectors = only.map((selector) => swap(selector, dark, DARK));
  });
}

export function slim(css, vocabulary, own) {
  const { source, dark, light, skip } = css;
  const flat = transform({ filename: 'library.css', code: Buffer.from(source), include: Features.Nesting, errorRecovery: true });
  const root = postcss.parse(flat.code.toString());
  root.walkComments((node) => node.remove());
  root.walkAtRules(/^(font-face|charset|import)$/, (node) => node.remove());
  followScheme(root, { dark, light });
  dropUnused(root, vocabulary, skip);
  dropUnread(root, own);
  return root.toString();
}

export function finish(css) {
  return transform({ filename: 'theme.css', code: Buffer.from(css), minify: true }).code.toString();
}
