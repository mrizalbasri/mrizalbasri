// Draws every image used by README.md. Run: node scripts/generate-profile.mjs
// Needs an authenticated `gh` for the live repository and contribution data.
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';

const username = 'mrizalbasri';
const out = new URL('../assets/profile/', import.meta.url);
const art = (name, encoding) => readFileSync(new URL(`./art/${name}`, import.meta.url), encoding);

const themes = {
  light: { fg: '#14161c', muted: '#59606f', tile: '#dcdfe8', ink: '#a9afbf', accent: '#2a52e8', levels: ['#e6e8ee', '#c3d0fb', '#8fa8f7', '#5577ee', '#2a52e8'] },
  dark: { fg: '#e6e7ee', muted: '#9a9fae', tile: '#2c313d', ink: '#596073', accent: '#7c9cff', levels: ['#1f232c', '#26345f', '#38509b', '#5876d8', '#9db5ff'] },
};

const escape = (text) => String(text).replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' })[char]);
const number = (value) => new Intl.NumberFormat('en-US').format(value);
const font = (name) => `@font-face{font-family:${name};src:url(data:font/woff2;base64,${art(`${name}.woff2`, 'base64')})}`;
const fonts = font('display') + font('text');

function svg(file, width, height, label, body, css = '') {
  mkdirSync(out, { recursive: true });
  writeFileSync(new URL(`${file}.svg`, out), `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${escape(label)}">
<style>${fonts}.d{font-family:display,sans-serif;letter-spacing:-.03em}.t{font-family:text,sans-serif;letter-spacing:-.01em}${css}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>
<defs><filter id="lift" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#0b0d14" flood-opacity=".32"/></filter></defs>
${body}
</svg>\n`);
}

const text = (x, y, size, fill, content, { face = 't', anchor = 'start' } = {}) =>
  `<text class="${face}" x="${x}" y="${y}" font-size="${size}" fill="${fill}" text-anchor="${anchor}">${escape(content)}</text>`;

// ---------- stickers ----------
const icons = JSON.parse(art('icons.json', 'utf8'));
const sticker = (icon, scale) => `<g transform="scale(${scale}) translate(-12 -12)" filter="url(#lift)"><path d="${icon.path}" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/><path d="${icon.path}" fill="${icon.hex}"/></g>`;
const bobCss = '.bob{animation:bob 3.6s ease-in-out infinite}@keyframes bob{0%,100%{transform:translateY(3px) rotate(-6deg)}50%{transform:translateY(-6px) rotate(6deg)}}';

// ---------- hero ----------
// The character breaks into tiles from right to left, floats, then rebuilds itself, forever.
// README.md serves the still version to visitors who prefer reduced motion.
function character(box) {
  const { columns, tiles } = JSON.parse(art('character-tiles.json', 'utf8'));
  const cell = box.w / columns;
  const random = (seed) => { const v = Math.sin(seed * 127.1) * 43758.5453; return v - Math.floor(v); };
  const pieces = tiles.map(([column, row, color], i) => {
    const right = column / columns;
    const dx = (random(i + 1) - 0.42) * (24 + right * 74);
    const dy = -(8 + random(i + 500) * (24 + right * 52)) + row * 0.6;
    const delay = (1 - (column + 0.5) / columns) * 1.2;
    return `<rect class="bit" x="${(box.x + column * cell).toFixed(1)}" y="${(box.y + row * cell).toFixed(1)}" width="${(cell + 0.3).toFixed(1)}" height="${(cell + 0.3).toFixed(1)}" rx="2" fill="${color}" style="--x:${dx.toFixed(0)}px;--y:${dy.toFixed(0)}px;--r:${((random(i + 900) - 0.5) * 150).toFixed(0)}deg;animation-delay:${delay.toFixed(2)}s"/>`;
  }).join('');
  return `<g class="sway" style="transform-origin:${box.x + box.w / 2}px ${box.y + box.w * 1.4}px"><g filter="url(#lift)"><image class="whole" href="data:image/webp;base64,${art('character.webp', 'base64')}" x="${box.x}" y="${box.y}" width="${box.w}" height="${box.w * 515 / 340}"/></g>${pieces}</g>`;
}
// 9s loop. The wipe takes 1.2s (13.33%), the same spread as the per-column tile delay.
const characterCss = '.sway{animation:sway 4.5s ease-in-out infinite}@keyframes sway{0%,100%{transform:rotate(-1.4deg)}50%{transform:rotate(1.4deg)}}.whole{animation:wipe 9s linear infinite}@keyframes wipe{0%,12%{clip-path:inset(0 0 0 0)}25.33%{clip-path:inset(0 100% 0 0)}25.34%,62%{clip-path:inset(0 0 0 100%)}75.33%,100%{clip-path:inset(0 0 0 0)}}.bit{opacity:0;transform-box:fill-box;transform-origin:center;animation:bit 9s ease-in-out infinite backwards}@keyframes bit{0%,11.6%{opacity:0;transform:none}12%{opacity:1;transform:none}29%{transform:translate(var(--x),var(--y)) rotate(var(--r)) scale(.8)}43%{transform:translate(calc(var(--x)*1.2),calc(var(--y)*1.3)) rotate(calc(var(--r)*1.4)) scale(.8)}60.5%{transform:none}62.4%{opacity:1;transform:none}62.8%,100%{opacity:0;transform:none}}';

function hero(theme, c, mobile, still = false) {
  const [width, height] = mobile ? [400, 500] : [880, 350];
  const size = mobile ? 66 : 88;
  const step = size * 0.98;
  const x = mobile ? 6 : 340;
  const top = mobile ? 62 : 112;
  const face = mobile ? { x: 128, y: 230, w: 254 } : { x: 10, y: 8, w: 258 };
  const why = mobile ? { x: 74, y: 318 } : { x: 264, y: 34 };
  const line = top + step * 2 + size * 0.2;
  const end = x + size * 4.05;
  const floating = mobile ? [['TypeScript', 48, 410, 1.8], ['Python', 92, 462, 1.5]] : [['TypeScript', 790, 262, 2.1], ['Python', 842, 312, 1.7], ['Svelte', 752, 324, 1.5]];
  svg(`hero-${still ? 'still-' : mobile ? 'mobile-' : ''}${theme}`, width, height, 'I build AI that shows its work.', `
${character(face)}
${text(x, top, size, c.fg, 'I build AI', { face: 'd' })}
${text(x, top + step, size, c.fg, 'that shows', { face: 'd' })}
${text(x, top + step * 2, size, c.accent, 'its work.', { face: 'd' })}
<path class="line" pathLength="1" d="M${x + 4} ${line + 4}C${x + size} ${line - 5} ${x + size * 2.4} ${line - 3} ${end} ${line + 1}" fill="none" stroke="${c.accent}" stroke-width="${size * 0.07}" stroke-linecap="round"/>
${floating.map(([name, fx, fy, scale], i) => `<g transform="translate(${fx} ${fy})"><g class="bob" style="animation-delay:${-i * 1.3}s">${sticker(icons.find((icon) => icon.name === name), scale)}</g></g>`).join('')}
<g transform="translate(${why.x} ${why.y})"><g class="why" filter="url(#lift)">
<path d="M-40-24h80a12 12 0 0 1 12 12v24a12 12 0 0 1-12 12h-${mobile ? 6 : 56}l${mobile ? '4 15-22-15h-56' : '-20 15 4-15h-8'}a12 12 0 0 1-12-12v-24a12 12 0 0 1 12-12z" fill="#14161c" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>
${text(0, 8, 25, '#fff', 'why?', { face: 'd', anchor: 'middle' })}</g></g>`,
  still ? '.bit{display:none}.why{transform:rotate(5deg)}' : `${characterCss}${bobCss}.line{stroke-dasharray:1;animation:draw 9s cubic-bezier(.4,0,.2,1) infinite}@keyframes draw{0%{stroke-dashoffset:1;opacity:0}1%{opacity:1}12%,86%{stroke-dashoffset:0;opacity:1}97%{opacity:1}98%,100%{stroke-dashoffset:-1;opacity:0}}.why{transform:rotate(5deg);animation:tilt 4.5s ease-in-out infinite}@keyframes tilt{0%,100%{transform:rotate(5deg)}30%{transform:rotate(-3deg) translateY(-3px)}55%{transform:rotate(7deg) scale(1.09)}75%{transform:rotate(-4deg) scale(1.04)}}`);
}

// ---------- tools ----------
// Wide: two rows that glide past each other. Narrow: a grid of bobbing stickers.
function tools(theme, c, mobile) {
  const label = `Tools I use: ${icons.map((icon) => icon.name).join(', ')}`;
  const file = `tools-${mobile ? 'mobile-' : ''}${theme}`;
  const columns = mobile ? 4 : 9;
  const width = mobile ? 400 : 880;
  const cell = width / columns;
  const item = (icon, i, x, y) => `<g transform="translate(${x} ${y})"><g class="bob" style="animation-delay:${(-(i % columns) * 0.4).toFixed(1)}s">${sticker(icon, mobile ? 1.9 : 2.1)}</g>${text(0, 49, mobile ? 14 : 15, c.muted, icon.name, { anchor: 'middle' })}</g>`;
  if (mobile) {
    svg(file, width, Math.ceil(icons.length / columns) * 98, label, icons.map((icon, i) => item(icon, i, cell * (i % columns + 0.5), 98 * Math.floor(i / columns) + 40)).join('\n'), bobCss);
    return;
  }
  const rows = [icons.slice(0, 9), icons.slice(9)].map((row, r) => `<g class="row${r}">${[...row, ...row].map((icon, i) => item(icon, i, cell * (i + 0.5), 112 * r + 40)).join('')}</g>`).join('\n');
  svg(file, width, 224, label, `<linearGradient id="g"><stop stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="edge"><rect width="${width}" height="224" fill="url(#g)"/></mask><g mask="url(#edge)">${rows}</g>`,
    `${bobCss}.row0{animation:slide 32s linear infinite}.row1{animation:slide 32s linear infinite reverse}@keyframes slide{to{transform:translateX(-${width}px)}}`);
}

// ---------- live data ----------
const query = `query($login: String!, $cursor: String) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount contributionLevel } } } }
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      pageInfo { hasNextPage endCursor }
      nodes { name createdAt primaryLanguage { name } }
    }
  }
}`;

function fetchData() {
  let cursor;
  let calendar;
  const repos = [];
  do {
    const args = ['api', 'graphql', '-f', `query=${query}`, '-f', `login=${username}`];
    if (cursor) args.push('-f', `cursor=${cursor}`);
    const result = JSON.parse(execFileSync('gh', args, { encoding: 'utf8' }));
    if (result.errors || !result.data?.user) throw new Error('GitHub profile query failed');
    const { contributionsCollection, repositories } = result.data.user;
    calendar ??= contributionsCollection.contributionCalendar;
    repos.push(...repositories.nodes);
    cursor = repositories.pageInfo.hasNextPage ? repositories.pageInfo.endCursor : null;
  } while (cursor);
  return { calendar, repos: repos.filter((repo) => repo.name !== username) };
}

const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const codes = { TypeScript: 'TS', JavaScript: 'JS', Python: 'Py', 'Jupyter Notebook': 'Nb', Svelte: 'Sv', Astro: 'As', Go: 'Go', PHP: 'Ph', Blade: 'Bl', Java: 'Jv', 'C++': 'C+', HTML: 'Ht', CSS: 'Cs' };

// Repositories listed in the README.md projects table.
const projects = new Set(['equora', 'betah', 'tera', 'vaultpass', 'prism', 'hygeia']);

// One tile per public repository, stacked on the month it was created.
function repoWall(theme, c, repos, mobile) {
  const now = new Date();
  const count = mobile ? 12 : 26;
  const months = Array.from({ length: count }, (_, i) => new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - count + 1 + i, 1)).toISOString().slice(0, 7));
  const stacks = months.map((month) => repos.filter((repo) => repo.createdAt.startsWith(month)).sort((a, b) => a.createdAt.localeCompare(b.createdAt)));
  const shown = stacks.flat().length;
  const tallest = Math.max(1, ...stacks.map((stack) => stack.length));
  const width = mobile ? 400 : 880;
  const cell = width / count;
  const tile = cell - 4;
  const top = 74;
  const base = top + tallest * cell;
  const heading = `${shown} public repos since ${monthNames[Number(months[0].slice(5)) - 1]} ${months[0].slice(0, 4)}`;
  svg(`repos-${mobile ? 'mobile-' : ''}${theme}`, width, base + 34, `${heading}, stacked by the month each one started. Highlighted tiles are the projects shown above.`, `
${text(2, 28, mobile ? 24 : 28, c.fg, heading, { face: 'd' })}
${text(2, 53, mobile ? 14.5 : 16, c.muted, 'Stacked by start month. Blue ones are in the table above.')}
${stacks.map((stack, i) => {
    const x = i * cell + 2;
    const label = i % (mobile ? 2 : 3) === (count - 1) % (mobile ? 2 : 3) ? text(x + tile / 2, base + 24, mobile ? 14 : 14.5, c.muted, monthNames[Number(months[i].slice(5)) - 1] + (months[i].endsWith('-01') ? ` ${months[i].slice(2, 4)}` : ''), { anchor: 'middle' }) : '';
    if (!stack.length) return `<circle cx="${x + tile / 2}" cy="${base - 6}" r="2.5" fill="${c.ink}"/>${label}`;
    return stack.map((repo, level) => {
      const y = base - (level + 1) * cell + 4;
      const featured = projects.has(repo.name.toLowerCase());
      return `<g class="drop" style="animation-delay:${(i * (mobile ? 0.2 : 0.11) + level * 0.09).toFixed(2)}s"><g${featured ? ` transform="rotate(${level % 2 ? 5 : -5} ${x + tile / 2} ${y + tile / 2})" filter="url(#lift)"` : ''}><rect x="${x}" y="${y}" width="${tile}" height="${tile}" rx="6" fill="${featured ? '#2a52e8' : c.tile}"${featured ? ' stroke="#fff" stroke-width="2.5"' : ''}/>${text(x + tile / 2, y + tile / 2 + 5, 14, featured ? '#fff' : c.muted, codes[repo.primaryLanguage?.name] ?? '', { anchor: 'middle' })}</g></g>`;
    }).join('') + label;
  }).join('\n')}`, '.drop{animation:drop 12s cubic-bezier(.3,0,.2,1) infinite backwards}@keyframes drop{0%{opacity:0;transform:translateY(-46px)}5%{opacity:1;transform:translateY(3px)}7%,40%,48%,84%{opacity:1;transform:none}44%{transform:translateY(-7px)}90%,100%{opacity:0;transform:translateY(16px)}}');
}

// A year of contributions. The busiest day becomes a sticker.
function activity(theme, c, calendar, mobile) {
  const weeks = calendar.weeks.slice(mobile ? -22 : -53);
  const width = mobile ? 400 : 880;
  const cell = width / weeks.length;
  const size = cell - 3;
  const levels = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE'];
  const busiest = calendar.weeks.flatMap((week) => week.contributionDays).reduce((a, b) => (b.contributionCount > a.contributionCount ? b : a));
  const [, month, day] = busiest.date.split('-').map(Number);
  const heading = `${number(calendar.totalContributions)} contributions in a year`;
  const detail = `The busiest day was ${monthNames[month - 1]} ${day}, with ${number(busiest.contributionCount)}.`;
  let star = '';
  const cells = weeks.map((week, i) => `<g class="week" style="animation-delay:${(i * 0.09 - 6).toFixed(2)}s">${week.contributionDays.map((entry) => {
    const x = i * cell + 1.5;
    const y = 76 + new Date(entry.date).getUTCDay() * cell;
    if (entry.date === busiest.date) {
      star = `<g class="star" filter="url(#lift)"><rect x="${x - 4}" y="${y - 4}" width="${size + 8}" height="${size + 8}" rx="6" fill="#2a52e8" stroke="#fff" stroke-width="3"/></g>`;
      return '';
    }
    return `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${size.toFixed(1)}" height="${size.toFixed(1)}" rx="4" fill="${c.levels[levels.indexOf(entry.contributionLevel)]}"/>`;
  }).join('')}</g>`).join('\n');
  svg(`activity-${mobile ? 'mobile-' : ''}${theme}`, width, Math.ceil(76 + cell * 7 + 12), `${heading}. ${detail}`, `
${text(2, 28, mobile ? 24 : 28, c.fg, heading, { face: 'd' })}
${text(2, 53, mobile ? 14.5 : 16, c.muted, detail)}
${cells}${star}`, '.week{animation:w 3.6s ease-in-out infinite}@keyframes w{0%,100%{transform:translateY(3px)}50%{transform:translateY(-6px)}}.star{transform-box:fill-box;transform-origin:center;transform:rotate(-8deg);animation:s 6s ease-in-out infinite}@keyframes s{0%,60%,100%{transform:rotate(-8deg)}70%{transform:rotate(8deg) scale(1.2)}}');
}

const { calendar, repos } = fetchData();
for (const [theme, colors] of Object.entries(themes)) {
  hero(theme, colors, false, true);
  for (const mobile of [false, true]) {
    hero(theme, colors, mobile);
    tools(theme, colors, mobile);
    repoWall(theme, colors, repos, mobile);
    activity(theme, colors, calendar, mobile);
  }
}
console.log(`Drew the profile from ${repos.length} public repos and ${calendar.totalContributions} contributions.`);
