// Draws the pictures in this folder: `node docs/diagrams/draw.js`, or with names to draw only those.
// Each page is HTML and CSS, drawn by Playwright and saved as lossless WebP by cwebp. Needs Node, cwebp, and
// `npm install --no-save playwright && npx playwright install chromium`. The font comes from Google Fonts.
// Change the words in `pages`, run it, and look at every picture you changed.
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const css = `*{box-sizing:border-box;margin:0}body{width:880px;font:15px/1.4 Inter,sans-serif;-webkit-font-smoothing:antialiased;background:#fff;color:#16181d;padding:28px 24px 30px;position:relative}
h1{font:700 28px/1.1 "Inter Tight";letter-spacing:-.02em}.s{color:#6a7080;margin:6px 0 22px}h2{font:700 20px/1.2 "Inter Tight";margin:28px 0 14px}
.row{display:grid;grid-template-columns:repeat(4,1fr);gap:40px;align-items:center}.row.three{grid-template-columns:repeat(3,1fr)}.row+.row{margin-top:48px}
.col{display:grid;gap:10px}.c{border:1.5px solid #e3e6ec;border-radius:14px;padding:12px 14px;background:#fff;box-shadow:0 1px 2px #10182808,0 6px 18px #1018280d}
.w{font-size:13px;color:#6a7080;font-weight:500;margin-bottom:2px}.t{font-weight:600;font-size:16px;line-height:1.3;text-wrap:balance}.p{font-size:14px;line-height:1.35;color:#565c6b;margin-top:4px;text-wrap:pretty}
.y{background:#3b5bfd;border-color:#3b5bfd;color:#fff}.y .w,.y .p{color:#dbe2ff}.k{border-color:#3b5bfd;background:#f4f6ff}
.notes{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:12px;margin-top:24px}.n{background:#f5f6f8;border-radius:12px;padding:11px 14px;font-size:14px;color:#454b59}.n b{color:#16181d;font-weight:600}
#lines{position:absolute;left:0;top:0;pointer-events:none}
.map{display:grid;grid-template-columns:200px 1fr 190px;column-gap:112px;align-items:center}.map .col{gap:56px}.box{background:#f5f6f8;border-radius:18px;padding:14px;display:grid;gap:10px}.box .c{box-shadow:none}`;
const text = (t, p) => `<div class="t">${t}</div>${p ? `<p class="p">${p}</p>` : ''}`;
// A step: who does it, what, and a detail. A choice: a list of [what, detail, 'k' if you decide, 'stop' if it ends there].
const step = (w, t, p) => `<div class="col"><div class="c go ${w === 'You' ? 'y' : ''}"><div class="w">${w}</div>${text(t, p)}</div></div>`;
const choice = (...options) =>
  `<div class="col">${options.map(([t, p, k, stop]) => `<div class="c ${k ? 'k' : ''} ${stop ? '' : 'go'}">${text(t, p)}</div>`).join('')}</div>`;
const row = (...cols) => `<div class="row ${cols.length === 3 ? 'three' : ''}">${cols.join('')}</div>`;
const head = (t, s) => `<h1>${t}</h1><p class="s">${s}</p>`;
const notes = (...all) => `<div class="notes">${all.map(([b, t]) => `<div class="n"><b>${b}</b> ${t}</div>`).join('')}</div>`;
const pages = {
  '1-pick-a-skill':
    head('How your agent picks a skill', 'You just ask. It finds the right skill in your list.') +
    row(
      step('You', '"Review this branch"'),
      step('Your agent', 'Checks the skills you have on'),
      choice(['One fits', 'Uses it, no questions'], ['Several fit', 'Asks you which one, every time', 'k'], ['None fits', 'Works without a skill', '', 'stop']),
      step('Your agent', 'Says "Using code-review"', 'Your own notes win over the skill.'),
    ) +
    notes(['You named a skill that is off?', 'Your agent offers to turn it on first.']),
  '2-set-up':
    head('Set up', 'One command for Claude Code, OpenCode, Pi and Freehand.') +
    row(
      step('You', 'Clone the project and run ./install.sh'),
      step('index.py', 'Downloads 4 skill repos', 'At fixed versions.'),
      step('You', 'Say yes to each change', 'Only these are outside the project folder.'),
      choice(['Link', 'So your agents find the skill'], ['Short text', 'Tells your agents when to use it'], ['Access', 'Lets Claude Code read the skills']),
    ) +
    row(step('You', 'Tick the skills you want', '8 are on to start with.'), step('Your agent', 'Ready', 'From your next session.')),
  '3-private-copy':
    head('Private copy', 'Optional. Your choices, safe on your own GitHub.') +
    row(
      step('You', '"Back up my skills"'),
      step('Your agent', 'Explains what it will make, and asks'),
      choice(['You say yes', 'A private repo is made: my-skill-index', 'k'], ['You say no', 'Your choices stay on this computer', '', 'stop']),
      step('index.py', 'Pushes every change from now on'),
    ) +
    '<h2>On a new computer</h2>' +
    row(step('You', 'Clone your private copy and run its ./install.sh'), step('index.py', 'Downloads the same skills', 'At the same versions.')),
  '4-add-a-repo':
    head('Add a repo', 'You decide who to trust, and which skills to use.') +
    row(
      step('You', '"Add the repo owner/skills"'),
      step('index.py', 'Checks your list of trusted authors', 'Nothing is downloaded yet.'),
      choice(['On your list', 'Carries on'], ['Not on your list', 'Your agent asks if you are sure. Yes adds the author, no stops', 'k']),
      step('index.py', 'Downloads it', 'All its skills start off.'),
    ) +
    row(
      step('Your agent', 'Shows you the skills'),
      step('You', 'Pick the skills you want'),
      step('A fresh agent', 'Checks each one', 'It reads every file in the skill, and has no tools.'),
      choice(['Nothing found', 'Turned on'], ['A concern, or a failed check', 'Only you can approve it, by typing its name in a terminal', 'k']),
    ),
  '5-update':
    head('Update', 'Nothing changes until you accept.') +
    row(
      step('You', '"Update my skills"'),
      step('A fresh agent', 'Checks the new version', 'Only skills that are on and changed. You keep using the old one.'),
      step('Your agent', 'Shows what changed', 'And any concerns.'),
      choice(['You accept', 'Switches to the new version', 'k'], ["You don't", 'The old version stays']),
    ) +
    notes(['A concern?', 'That skill goes off when you accept.'], ["Don't like the new version?", 'Say "undo that" to go back.']),
  '6-make-it-yours':
    head('Make it yours', 'Give any skill your own rules.') +
    row(
      step('You', '"With humanizer, never change quotes"'),
      step('index.py', 'Saves it in your notes', 'Updates never touch them.'),
      step('Your agent', 'Follows it every time it uses humanizer', 'Your rule wins over the skill.'),
    ) +
    notes(['Changed your mind?', 'Say "undo that", or ask your agent to change the note.']),
  '7-where-things-live':
    head('Where things live', 'Your choices only go to your private copy.') +
    `<div class="map"><div class="col"><div class="c" id="public">${text('Public project', 'The skill, the scripts and the default list')}</div><div class="c k" id="private">${text('Your private copy', 'The project plus your choices. Optional')}</div></div>` +
    `<div class="box" id="computer"><div class="t">Your computer</div><div class="c">${text('Project files', 'skill/, index.py and the rest')}</div><div class="c k">${text('Your choices', 'Your list, notes and trusted authors')}</div><div class="c">${text('Downloaded skills', 'In personal/repos/, which Git ignores')}</div></div>` +
    `<div class="c" id="repos">${text('Skill repos on GitHub', '4 to start with')}</div></div>` +
    notes(
      ['Never public:', 'index.py refuses to push your choices to a public repo, and a Git hook guards the public project.'],
      ['One gap:', 'nothing stops you from pushing to a public fork by hand.'],
    ),
};

// Runs in the page, once it is laid out: draws the lines between the cards.
function connect() {
  const box = e => {
    const r = e.getBoundingClientRect();
    return { l: r.left, r: r.right, t: r.top, b: r.bottom, x: (r.left + r.right) / 2, y: (r.top + r.bottom) / 2 };
  };
  const lines = [];
  const line = (d, color = '#c3c8d4', more = '') => lines.push(`<path d="${d}" stroke="${color}" ${more}/>`);
  const rows = [...document.querySelectorAll('.row')];
  rows.forEach((row, n) => {
    const cols = [...row.children];
    cols.slice(1).forEach((col, i) => {
      for (const from of cols[i].querySelectorAll('.go'))
        for (const to of col.children) {
          const [a, b] = [box(from), box(to)];
          const m = (a.r + b.l) / 2;
          line(`M${a.r} ${a.y}C${m} ${a.y} ${m} ${b.y} ${b.l} ${b.y}`);
        }
    });
    if (rows[n + 1] && row.nextElementSibling === rows[n + 1]) {
      const [a, b] = [box(cols.at(-1)), box(rows[n + 1].children[0])];
      const y = (box(row).b + box(rows[n + 1]).t) / 2;
      line(`M${a.x} ${a.b}V${y - 10}q0 10 -10 10H${b.x + 10}q-10 0 -10 10V${b.t}`);
    }
  });
  if (document.querySelector('.map')) {
    const [pub, priv, pc, repos] = ['public', 'private', 'computer', 'repos'].map(id => box(document.getElementById(id)));
    const arrow = (x1, x2, y, color) => {
      const s = Math.sign(x2 - x1);
      line(`M${x1 + 6 * s} ${y}H${x2 - 6 * s}M${x2 - 13 * s} ${y - 6}l${7 * s} 6l${-7 * s} 6`, color);
    };
    const label = (x, y, words) =>
      words.forEach((w, i) => lines.push(`<text x="${x}" y="${y + i * 18}" text-anchor="middle" fill="#454b59" font-family="Inter" font-size="14" font-weight="500">${w}</text>`));
    const left = (pub.r + pc.l) / 2;
    const right = (pc.r + repos.l) / 2;
    arrow(pub.r, pc.l, pub.y - 14, '#9aa1b2');
    label(left, pub.y - 24, ['clone, pull']);
    arrow(pc.l, priv.r, priv.y + 8, '#3b5bfd');
    label(left, priv.y + 32, ['every change']);
    arrow(repos.l, pc.r, repos.y, '#9aa1b2');
    label(right, repos.y - 30, ['at the versions', 'in your list']);
    const [y1, y2] = [pub.y + 14, priv.y - 24];
    line(`M${pc.l - 6} ${y2}C${left} ${y2} ${left} ${y1} ${pub.r + 6} ${y1}`, '#d92d20', 'stroke-dasharray="5 5"');
    const y = (y1 + y2) / 2;
    lines.push(`<circle cx="${left}" cy="${y}" r="12" fill="#fff" stroke="#d92d20"/>`);
    line(`M${left - 5} ${y - 5}l10 10m0 -10l-10 10`, '#d92d20');
  }
  document.body.insertAdjacentHTML(
    'beforeend',
    `<svg id="lines" width="${innerWidth}" height="${document.body.offsetHeight}" fill="none" stroke-width="2">${lines.join('')}</svg>`,
  );
}

const fonts = 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Inter+Tight:wght@600;700&display=swap';

async function main() {
  const names = process.argv.slice(2);
  const unknown = names.filter(name => !pages[name]);
  if (unknown.length) throw new Error(`no such picture: ${unknown}. There are: ${Object.keys(pages).join(', ')}`);
  const browser = await chromium.launch();
  try {
    for (const name of names.length ? names : Object.keys(pages)) {
      const page = await browser.newPage({ viewport: { width: 880, height: 200 }, deviceScaleFactor: 2 });
      await page.setContent(
        `<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="${fonts}"><style>${css}</style>${pages[name]}`,
        { waitUntil: 'networkidle' },
      );
      await page.evaluate(() => document.fonts.ready);
      if (!(await page.evaluate(() => [...document.fonts].some(font => font.status === 'loaded'))))
        throw new Error('the font could not be loaded');
      await page.evaluate(connect);
      const png = await page.screenshot({ fullPage: true });
      execFileSync('cwebp', ['-quiet', '-lossless', '-z', '9', '-o', `${__dirname}/${name}.webp`, '--', '-'], { input: png });
      console.log(name);
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error.message);
  process.exit(1);
});
