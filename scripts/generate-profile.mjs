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

// ---------- track ----------
// One road runs through every image below the hero. Each image draws its own piece, and the
// pieces meet because they share the x positions here. Dashes stay in phase across images
// because every piece holds a whole number of them.
const rail = (mobile) => ({ width: mobile ? 400 : 880, left: mobile ? 48 : 64, right: mobile ? 392 : 868, edge: 8 });

function track(c, x, y, ...steps) {
  let d = `M${x} ${y}`;
  let length = 0;
  for (const step of steps) {
    const [x1, y1, x2, y2, x3, y3] = step.length === 2 ? [x, y, ...step, ...step] : step;
    d += step.length === 2 ? `L${step.join(' ')}` : `C${step.join(' ')}`;
    let [px, py] = [x, y];
    for (let t = 0.05; t < 1.001; t += 0.05) {
      const u = 1 - t;
      const at = (a, b, e, f) => u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * e + t ** 3 * f;
      const [nx, ny] = [at(x, x1, x2, x3), at(y, y1, y2, y3)];
      length += Math.hypot(nx - px, ny - py);
      [px, py] = [nx, ny];
    }
    [x, y] = [x3, y3];
  }
  return `<path d="${d}" fill="none" stroke="${c.tile}" stroke-width="12"/><path class="road" d="${d}" pathLength="${Math.max(1, Math.round(length / 24)) * 24}" fill="none" stroke="${c.accent}" stroke-width="4" stroke-linecap="round"/>`;
}
const trackCss = '.road{stroke-dasharray:9 15;animation:road .9s linear infinite}@keyframes road{from{stroke-dashoffset:24}to{stroke-dashoffset:0}}';

// ---------- projects ----------
const projects = [
  { id: 'equora', name: 'Equora', stack: 'SvelteKit, FastAPI', lines: ['Compares school facilities across Indonesia', 'and simulates who should get funding first'] },
  { id: 'betah', name: 'Betah', stack: 'Next.js, FastAPI, XGBoost, SHAP', lines: ['Predicts employee attrition and explains', 'the reasons behind each score'] },
  { id: 'tera', name: 'Tera', stack: 'SvelteKit, FastAPI, LangGraph', lines: ['Checks reimbursement receipts against policy', 'and asks when something is unclear'] },
  { id: 'vaultpass', name: 'VaultPass', stack: 'Tauri, Rust, React', lines: ['Offline password manager that lets an AI', 'agent use a key without seeing it'] },
  { id: 'prism', name: 'PRISM', stack: 'Next.js, FastAPI, PostgreSQL', lines: ['English placement test covering six skills,', 'with AI feedback'] },
  { id: 'hygeia', name: 'Hygeia', stack: 'Go, SvelteKit, PostgreSQL', lines: ['Health data exchange where nothing is', 'shared until the patient agrees'] },
];

const codeLab = { id: 'codelab', name: 'Code Lab', stack: 'Community', lines: ['Student coding community I founded', 'at President University Pekanbaru'] };

// One stop on the road: a logo sticker with a name, a description and a short note.
function stop(theme, c, mobile, project, side, delay) {
  const { width, left } = rail(mobile);
  const height = mobile ? 124 : 92;
  const swing = mobile ? 18 : 28;
  const x = left + (mobile ? 48 : 70);
  const cx = left + side * swing * 0.75;
  const box = mobile ? 44 : 56;
  const name = (y, size) => text(x, y, size, c.fg, project.name, { face: 'd' }).replace('class="d"', 'class="d name"');
  const body = mobile
    ? `${name(32, 23)}${project.lines.map((line, k) => text(x, 56 + k * 20, 13.8, c.muted, line)).join('')}${text(x, 98, 13.5, c.accent, project.stack)}`
    : `${name(40, 26)}${text(width - 12, 39, 15.5, c.accent, project.stack, { anchor: 'end' })}${text(x, 66, 16.5, c.muted, project.lines.join(' '))}`;
  svg(`${project.id}-${mobile ? 'mobile-' : ''}${theme}`, width, height, `${project.name}. ${project.lines.join(' ')}. ${project.stack}.`, `${track(c, left, 0, [left + side * swing, height / 3, left + side * swing, height * 2 / 3, left, height])}
<g transform="translate(${cx} ${height / 2}) rotate(${side * 5})"><g class="stop" filter="url(#lift)"><rect x="${-box / 2 - 4}" y="${-box / 2 - 4}" width="${box + 8}" height="${box + 8}" rx="17" fill="#fff"/><clipPath id="logo"><rect x="${-box / 2}" y="${-box / 2}" width="${box}" height="${box}" rx="13"/></clipPath><image clip-path="url(#logo)" href="data:image/webp;base64,${art(`logos/${project.id}.webp`, 'base64')}" x="${-box / 2}" y="${-box / 2}" width="${box}" height="${box}"/></g></g>
${body}`, `${trackCss}.stop{animation:stop 9s ${delay}s ease-in-out infinite}.name{animation:name 9s ${delay}s ease-in-out infinite}@keyframes stop{0%,18%,100%{transform:none}5%{transform:scale(1.16) rotate(-9deg)}11%{transform:scale(1.08) rotate(6deg)}}@keyframes name{0%,20%,100%{fill:${c.fg}}5%,14%{fill:${c.accent}}}`);
}

function projectList(theme, c, mobile) {
  const { width, left, right } = rail(mobile);
  const height = 126;
  const road = track(c, right, 0, [right, 8], [right, 28, right - 10, 38, right - 30, 38], [left + 30, 38], [left + 10, 38, left, 48, left, 68], [left, 92, left - (mobile ? 6 : 10), height - 12, left, height]);
  svg(`projects-${mobile ? 'mobile-' : ''}${theme}`, width, height, 'Projects', road + text(left + (mobile ? 48 : 70), 96, 30, c.fg, 'Projects', { face: 'd' }), trackCss);
  projects.forEach((project, i) => stop(theme, c, mobile, project, i % 2 ? -1 : 1, i * 1.5));
}

// ---------- intro ----------
const intro = {
  wide: ['Informatics student at President University in Indonesia. I build web apps and AI', "systems, and I'm learning security along the way. Right now I'm building PRISM."],
  narrow: ['Informatics student at President University', 'in Indonesia. I build web apps and AI systems,', "and I'm learning security along the way.", "Right now I'm building PRISM."],
};

function about(theme, c, mobile) {
  const { width, left } = rail(mobile);
  const lines = mobile ? intro.narrow : intro.wide;
  const x = left + (mobile ? 48 : 70);
  const height = 84 + lines.length * 23;
  svg(`about-${mobile ? 'mobile-' : ''}${theme}`, width, height, `Hi, I'm Rizal. ${lines.join(' ')}`, `${track(c, left, 44, [left, 70], [left, height - 24, left - (mobile ? 6 : 10), height - 12, left, height])}
<circle class="pulse" cx="${left}" cy="44" r="13" fill="${c.accent}" stroke="#fff" stroke-width="4" filter="url(#lift)"/>${text(x, 54, 30, c.fg, "Hi, I'm Rizal.", { face: 'd' })}
${lines.map((line, i) => text(x, 82 + i * 23, mobile ? 13.8 : 17, c.muted, line)).join('')}`, `${trackCss}.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 1.8s ease-in-out infinite}@keyframes pulse{50%{transform:scale(1.18)}}`);
}

// Three linked images side by side, so each contact can have its own link.
function contacts(theme, c, mobile) {
  const { width: full, left, right } = rail(mobile);
  const width = full / 3;
  const height = 118;
  const y = 46;
  const exit = right - width * 2;
  const face = icons.find((icon) => icon.name === 'Hugging Face');
  const badge = (fill, inside) => `<g filter="url(#lift)"><rect x="-27" y="-27" width="54" height="54" rx="15" fill="${fill}" stroke="#fff" stroke-width="5"/>${inside}</g>`;
  const items = [
    ['site', 'My site', left + (mobile ? 36 : 110), track(c, left, 0, [left - 10, 17, left - 6, y, left + 40, y], [width, y]), badge('#14161c', '<g fill="none" stroke="#fff" stroke-width="3"><circle r="15"/><ellipse rx="6.5" ry="15"/><path d="M-15 0h30"/></g>')],
    ['linkedin', 'LinkedIn', width / 2, track(c, 0, y, [width, y]), badge('#0a66c2', text(0, 11, 31, '#fff', 'in', { face: 'd', anchor: 'middle' }))],
    ['huggingface', 'Hugging Face', exit - (mobile ? 58 : 124), track(c, 0, y, [exit - 30, y], [exit - 10, y, exit, y + 10, exit, y + 30], [exit, height]), sticker(face, 2.2)],
  ];
  items.forEach(([id, label, x, road, icon], i) => svg(`${id}-${mobile ? 'mobile-' : ''}${theme}`, width, height, label, `${road}<g transform="translate(${x} ${y})"><g class="bob" style="animation-delay:${-i * 1.2}s">${icon}</g></g>${text(x, 100, mobile ? 14 : 17, c.fg, label, { anchor: 'middle' })}`, trackCss + bobCss));
}

// ---------- tools ----------
// Wide: two rows that glide past each other. Narrow: a grid of bobbing stickers.
function tools(theme, c, mobile) {
  const { width, left, right } = rail(mobile);
  const label = `Stack: ${icons.map((icon) => icon.name).join(', ')}`;
  const file = `tools-${mobile ? 'mobile-' : ''}${theme}`;
  const inner = width - (mobile ? 24 : 36);
  const columns = mobile ? 4 : 9;
  const cell = inner / columns;
  const top = 104;
  const height = top + (mobile ? Math.ceil(icons.length / columns) * 96 : 228);
  const road = track(c, left, 0, [left + 14, 17, left - 4, 74, left + 52, 74], [right - 30, 74], [right - 10, 74, right, 84, right, 104], [right, height]);
  const title = text(left + (mobile ? 48 : 70), 46, 30, c.fg, 'Stack', { face: 'd' });
  const item = (icon, i, x, y) => `<g transform="translate(${x.toFixed(1)} ${y})"><g class="bob" style="animation-delay:${(-(i % columns) * 0.4).toFixed(1)}s">${sticker(icon, mobile ? 1.8 : 2.1)}</g>${text(0, 49, mobile ? 13.5 : 15, c.muted, icon.name, { anchor: 'middle' })}</g>`;
  if (mobile) {
    svg(file, width, height, label, road + title + icons.map((icon, i) => item(icon, i, cell * (i % columns + 0.5), top + 96 * Math.floor(i / columns) + 36)).join('\n'), trackCss + bobCss);
    return;
  }
  const rows = [icons.slice(0, 9), icons.slice(9)].map((row, r) => `<g class="row${r}">${[...row, ...row].map((icon, i) => item(icon, i, cell * (i + 0.5), top + 112 * r + 40)).join('')}</g>`).join('\n');
  svg(file, width, height, label, `<linearGradient id="g"><stop stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="edge" maskUnits="userSpaceOnUse" x="0" y="80" width="${inner}" height="${height}"><rect y="80" width="${inner}" height="${height}" fill="url(#g)"/></mask>${road}${title}<g mask="url(#edge)">${rows}</g>`,
    `${trackCss}${bobCss}.row0{animation:slide 32s linear infinite}.row1{animation:slide 32s linear infinite reverse}@keyframes slide{to{transform:translateX(-${inner}px)}}`);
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

// One tile per public repository, stacked on the month it was created.
function repoWall(theme, c, repos, mobile) {
  const now = new Date();
  const count = mobile ? 12 : 26;
  const months = Array.from({ length: count }, (_, i) => new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - count + 1 + i, 1)).toISOString().slice(0, 7));
  const stacks = months.map((month) => repos.filter((repo) => repo.createdAt.startsWith(month)).sort((a, b) => a.createdAt.localeCompare(b.createdAt)));
  const shown = stacks.flat().length;
  const tallest = Math.max(1, ...stacks.map((stack) => stack.length));
  const { width, right, edge } = rail(mobile);
  const inset = 26;
  const cell = (width - inset) / count;
  const tile = cell - 4;
  const top = 112;
  const base = top + tallest * cell;
  const heading = `${shown} public repos since ${monthNames[Number(months[0].slice(5)) - 1]} ${months[0].slice(0, 4)}`;
  const height = Math.ceil(base + 40);
  const road = track(c, right, 0, [right, 62], [right, 82, right - 10, 92, right - 30, 92], [edge + 30, 92], [edge + 10, 92, edge, 102, edge, 122], [edge, height]);
  svg(`repos-${mobile ? 'mobile-' : ''}${theme}`, width, height, `${heading}, stacked by the month each one started. Highlighted tiles are the projects shown above.`, `
${road}${text(2, 44, mobile ? 23 : 28, c.fg, heading, { face: 'd' })}
${text(2, 69, mobile ? 14.5 : 16, c.muted, 'Stacked by start month. Blue ones are listed above.')}
${stacks.map((stack, i) => {
    const x = inset + i * cell + 2;
    const label = i % (mobile ? 2 : 3) === (count - 1) % (mobile ? 2 : 3) ? text(x + tile / 2, base + 24, mobile ? 14 : 14.5, c.muted, monthNames[Number(months[i].slice(5)) - 1] + (months[i].endsWith('-01') ? ` ${months[i].slice(2, 4)}` : ''), { anchor: 'middle' }) : '';
    if (!stack.length) return `<circle cx="${x + tile / 2}" cy="${base - 6}" r="2.5" fill="${c.ink}"/>${label}`;
    return stack.map((repo, level) => {
      const y = base - (level + 1) * cell + 4;
      const featured = projects.some((project) => project.id === repo.name.toLowerCase());
      return `<g class="drop" style="animation-delay:${(i * (mobile ? 0.2 : 0.11) + level * 0.09).toFixed(2)}s"><g${featured ? ` transform="rotate(${level % 2 ? 5 : -5} ${x + tile / 2} ${y + tile / 2})" filter="url(#lift)"` : ''}><rect x="${x}" y="${y}" width="${tile}" height="${tile}" rx="6" fill="${featured ? '#2a52e8' : c.tile}"${featured ? ' stroke="#fff" stroke-width="2.5"' : ''}/>${text(x + tile / 2, y + tile / 2 + 5, 14, featured ? '#fff' : c.muted, codes[repo.primaryLanguage?.name] ?? '', { anchor: 'middle' })}</g></g>`;
    }).join('') + label;
  }).join('\n')}`, trackCss + '.drop{animation:drop 12s cubic-bezier(.3,0,.2,1) infinite backwards}@keyframes drop{0%{opacity:0;transform:translateY(-46px)}5%{opacity:1;transform:translateY(3px)}7%,40%,48%,84%{opacity:1;transform:none}44%{transform:translateY(-7px)}90%,100%{opacity:0;transform:translateY(16px)}}');
}

// A year of contributions. The busiest day becomes a sticker.
function activity(theme, c, calendar, mobile) {
  const weeks = calendar.weeks.slice(mobile ? -22 : -53);
  const { width, edge } = rail(mobile);
  const cell = width / weeks.length;
  const size = cell - 3;
  const levels = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE'];
  const busiest = calendar.weeks.flatMap((week) => week.contributionDays).reduce((a, b) => (b.contributionCount > a.contributionCount ? b : a));
  const [, month, day] = busiest.date.split('-').map(Number);
  const heading = `${number(calendar.totalContributions)} contributions in a year`;
  const detail = `The busiest day was ${monthNames[month - 1]} ${day}, with ${number(busiest.contributionCount)}.`;
  let star = '';
  let road = '';
  const cells = weeks.map((week, i) => `<g class="week" style="animation-delay:${(i * 0.09 - 6).toFixed(2)}s">${week.contributionDays.map((entry) => {
    const x = i * cell + 1.5;
    const y = 124 + new Date(entry.date).getUTCDay() * cell;
    if (entry.date === busiest.date) {
      const end = x + size / 2;
      road = track(c, edge, 0, [edge, 62], [edge, 82, edge + 10, 92, edge + 30, 92], [end - 24, 92], [end - 8, 92, end, 98, end, y]);
      star = `<g class="star" filter="url(#lift)"><rect x="${x - 4}" y="${y - 4}" width="${size + 8}" height="${size + 8}" rx="6" fill="#2a52e8" stroke="#fff" stroke-width="3"/></g>`;
      return '';
    }
    return `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${size.toFixed(1)}" height="${size.toFixed(1)}" rx="4" fill="${c.levels[levels.indexOf(entry.contributionLevel)]}"/>`;
  }).join('')}</g>`).join('\n');
  svg(`activity-${mobile ? 'mobile-' : ''}${theme}`, width, Math.ceil(124 + cell * 7 + 12), `${heading}. ${detail}`, `
${text(edge + 24, 44, mobile ? 23 : 28, c.fg, heading, { face: 'd' })}
${text(edge + 24, 69, mobile ? 14.5 : 16, c.muted, detail)}
${cells}${road}${star}`, trackCss + '.week{animation:w 3.6s ease-in-out infinite}@keyframes w{0%,100%{transform:translateY(3px)}50%{transform:translateY(-6px)}}.star{transform-box:fill-box;transform-origin:center;transform:rotate(-8deg);animation:s 6s ease-in-out infinite}@keyframes s{0%,60%,100%{transform:rotate(-8deg)}70%{transform:rotate(8deg) scale(1.2)}}');
}

const { calendar, repos } = fetchData();
for (const [theme, colors] of Object.entries(themes)) {
  hero(theme, colors, false, true);
  for (const mobile of [false, true]) {
    hero(theme, colors, mobile);
    about(theme, colors, mobile);
    stop(theme, colors, mobile, codeLab, 1, 0.8);
    contacts(theme, colors, mobile);
    projectList(theme, colors, mobile);
    tools(theme, colors, mobile);
    repoWall(theme, colors, repos, mobile);
    activity(theme, colors, calendar, mobile);
  }
}
console.log(`Drew the profile from ${repos.length} public repos and ${calendar.totalContributions} contributions.`);
