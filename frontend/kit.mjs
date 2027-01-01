// The stylesheet and licences of Tabler.
export const NOTICES = [
  { name: 'Tabler', dir: '@tabler/core', used: 'The stylesheet', file: 'licences/tabler.txt' },
  { name: 'Bootstrap', dir: 'bootstrap', used: 'A part of the stylesheet of Tabler' },
];

export function sheets(read) {
  const { version } = JSON.parse(read('@tabler/core/package.json'));
  const css = {
    source: read('@tabler/core/dist/css/tabler.css'),
    dark: ['[data-bs-theme=dark]', '[data-theme=dark]', '.theme-dark'],
    light: ['[data-bs-theme=light]', '[data-theme=light]'],
  };
  return [{ name: 'tabler', title: `Tabler ${version}`, css }];
}
