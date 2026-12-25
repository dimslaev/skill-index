// Draws the pictures in this folder: `node docs/diagrams/draw.js`, or with names to draw only those.
// Each page is HTML and CSS, saved as a PNG by Playwright. Needs Node, and `npm install --no-save playwright && npx playwright install chromium`.
// Change the words in `pages`, run it, and look at every picture you changed. The font comes from Google Fonts.
const { chromium } = require('playwright');
const css = `*{box-sizing:border-box;margin:0}body{width:430px;font:15px/1.4 Inter,sans-serif;-webkit-font-smoothing:antialiased;background:#fff;color:#16181d;padding:34px 22px 36px}
h1{font:700 30px/1.1 "Inter Tight";letter-spacing:-.02em;text-wrap:balance}h2{font:700 21px/1.2 "Inter Tight";letter-spacing:-.01em;margin-top:34px;padding-top:28px;border-top:1px solid #e3e6ec}
svg{display:block}.s{color:#6a7080;margin:8px 0 26px;text-wrap:pretty}h2+.s{margin:5px 0 20px}
.c{border:1.5px solid #e3e6ec;border-radius:16px;padding:15px 18px;background:#fff;box-shadow:0 1px 2px #10182808,0 6px 18px #1018280d}
.m{margin:0 30px}.w{font-size:13px;color:#6a7080;font-weight:500;margin-bottom:3px}.t{font-weight:600;font-size:16.5px;line-height:1.3;text-wrap:balance}.p{font-size:14.5px;color:#565c6b;margin-top:4px;text-wrap:pretty}
.y{background:#3b5bfd;border-color:#3b5bfd;color:#fff}.y .w,.y .p{color:#dbe2ff}
.g{display:grid;gap:10px}.g .c{padding:14px 13px;border-radius:14px}.g b{display:block;font-size:15px;line-height:1.25;font-weight:600}.g p{font-size:13.5px;color:#565c6b;margin-top:6px;line-height:1.35;text-wrap:pretty}
.k{border-color:#3b5bfd;background:#f4f6ff}.n{margin-top:24px;background:#f5f6f8;border-radius:14px;padding:14px 16px;font-size:14.5px;color:#454b59;text-wrap:pretty}.n b{color:#16181d;font-weight:600}.n+.n{margin-top:10px}
.box{background:#f5f6f8;border-radius:20px;padding:16px}.box .c{box-shadow:none}.box>b{font-weight:600;font-size:16.5px;display:block;margin-bottom:12px}
.f{display:grid;grid-template-columns:138px 1fr;gap:4px 12px;padding:9px 0;border-top:1px solid #edeff3;font-size:14.5px;align-items:baseline}.f:first-of-type{border:0}.f b{font-weight:600;overflow-wrap:anywhere}.f span{color:#454b59}
.grp{margin-top:14px}.grp h3{font:600 16.5px/1.3 Inter;margin-bottom:5px}.grp h3 small{display:block;font-weight:400;font-size:14px;color:#6a7080;margin-top:1px}.grp.y .f{border-color:#6f87fe}.grp.y .f span,.grp.y h3 small{color:#e4e9ff}.grp:not(.y) b{color:#2744d8}.adr .f{grid-template-columns:48px 1fr}`;
const card = (w, t, p = '', cls = '') =>
  `<div class="c m ${w === 'You' ? 'y' : ''} ${cls}"><div class="w">${w}</div><div class="t">${t}</div>${p ? `<p class="p">${p}</p>` : ''}</div>`;
const svg = (h, d, x = '') => `<svg width="386" height="${h}" fill="none" stroke="#c3c8d4" stroke-width="2"><path d="${d}"/>${x}</svg>`;
const L = svg(28, 'M193 0V28');
const xs = { 2: [94, 292], 3: [61, 193, 325] };
const fork = n => svg(46, xs[n].map(x => (x === 193 ? 'M193 0V46' : `M193 0C193 30 ${x} 14 ${x} 46`)).join(''));
const join = (n, from) =>
  svg(
    46,
    from
      .map(i => xs[n][i])
      .map(x => (x === 193 ? 'M193 0V46' : `M${x} 0C${x} 32 193 16 193 46`))
      .join(''),
  );
const opts = o =>
  `<div class="g" style="grid-template-columns:repeat(${o.length},1fr)">${o.map(([b, p, k]) => `<div class="c ${k ? 'k' : ''}"><b>${b}</b><p>${p}</p></div>`).join('')}</div>`;
const note = (b, t) => `<div class="n"><b>${b}</b> ${t}</div>`;
const head = (t, s) => `<h1>${t}</h1><p class="s">${s}</p>`;
const sec = (t, s) => `<h2>${t}</h2><p class="s">${s}</p>`;
const files = (t, sub, rows, cls = '') =>
  `<div class="c grp ${cls}"><h3>${t}${sub ? `<small>${sub}</small>` : ''}</h3>${rows.map(([a, b]) => `<div class="f"><b>${a}</b><span>${b}</span></div>`).join('')}</div>`;
const pages = {
  '1-pick-a-skill':
    head('How your agent picks a skill', 'You just ask. It finds the right skill in your list.') +
    card('You', '"Review this branch"') +
    L +
    card('Your agent', 'Checks the skills you have on') +
    fork(3) +
    opts([
      ['One fits', 'Uses it, no questions'],
      ['Several fit', 'Asks you which one, every time', 1],
      ['None fits', 'Works without a skill'],
    ]) +
    join(3, [0, 1]) +
    card('Your agent', 'Says "Using code-review"', 'Your own notes win over the skill.') +
    note('You named a skill that is off?', 'Your agent offers to turn it on first.'),
  '2-set-up':
    head('Set up', 'One command for Claude Code, OpenCode, Pi and Freehand.') +
    card('You', 'Clone the project and run ./install.sh') +
    L +
    card('index.py', 'Downloads 4 skill repos', 'At the versions that were already scanned.') +
    L +
    card('You', 'Say yes to each change', 'Only these are outside the project folder:') +
    fork(3) +
    opts([
      ['Link', 'So your agents find the skill'],
      ['Short text', 'Tells your agents when to use it'],
      ['Access', 'Lets Claude Code read the skills'],
    ]) +
    join(3, [0, 1, 2]) +
    card('Your agent', 'Ready, with 6 skills on', 'From your next session.'),
  '3-private-copy':
    head('Private copy', 'Optional. Your choices, safe on your own GitHub.') +
    card('You', '"Back up my skills"') +
    L +
    card('Your agent', 'Explains what it will make, and asks') +
    fork(2) +
    opts([
      ['You say yes', 'A private repo is made: my-skill-index', 1],
      ['You say no', 'Your choices stay on this computer'],
    ]) +
    join(2, [0]) +
    card('index.py', 'Pushes every change from now on') +
    sec('On a new computer', 'Same skills, same notes.') +
    card('You', 'Clone your private copy and run its ./install.sh') +
    L +
    card('index.py', 'Downloads the same skills', 'At the same versions.'),
  '4-add-a-repo':
    head('Add a repo', 'You decide who to trust, and which skills to use.') +
    card('You', '"Add the repo owner/skills"') +
    L +
    card('index.py', 'Checks your list of trusted authors', 'Nothing is downloaded yet.') +
    fork(2) +
    opts([
      ['On your list', 'Carries on'],
      ['Not on your list', 'Your agent asks: are you sure? Yes adds the author to your list, no stops', 1],
    ]) +
    join(2, [0, 1]) +
    card('index.py', 'Downloads and scans it', 'All its skills start off.') +
    L +
    card('Your agent', 'Shows the findings and the skills') +
    L +
    card('You', 'Pick the skills you want') +
    L +
    card('Your agent', 'Reads them in full', 'And tells you what it found.') +
    fork(2) +
    opts([
      ['Not flagged', 'Turned on'],
      ['Flagged', 'Only you can approve it, by typing its name in a terminal', 1],
    ]),
  '5-update':
    head('Update', 'Nothing changes until you accept.') +
    card('You', '"Update my skills"') +
    L +
    card('index.py', 'Downloads and scans the new version', 'You keep using the old one.') +
    L +
    card('Your agent', 'Shows what changed', 'And anything new the scan found.') +
    fork(2) +
    opts([
      ['You accept', 'Switches to the new version', 1],
      ["You don't", 'The old version stays'],
    ]) +
    note('Now flagged?', 'That skill goes off when you accept.') +
    note("Don't like the new version?", 'Say "undo" to go back.'),
  '6-make-it-yours':
    head('Make it yours', 'Give any skill your own rules.') +
    card('You', '"With humanizer, never change quotes"') +
    L +
    card('index.py', 'Saves it in your notes', 'Updates never touch them.') +
    L +
    card('Your agent', 'Follows it every time it uses humanizer', 'Your rule wins over the skill.') +
    note('Changed your mind?', 'Say "undo that", or ask your agent to change the note.'),
  '7-where-things-live':
    head('Where things live', 'Your choices only go to your private copy.') +
    `<div class="g" style="grid-template-columns:1fr 1fr"><div class="c"><b>Public project</b><p>The skill, the scripts and the default list</p></div><div class="c k"><b>Your private copy</b><p>The project plus your choices. Optional</p></div></div>` +
    `<svg width="386" height="112" fill="none" stroke="#9aa1b2" stroke-width="2" font-family="Inter" font-size="14" font-weight="500"><path d="M60 4V106M54 99l6 7 6-7"/><path d="M325 108V6M319 13l6-7 6 7" stroke="#3b5bfd"/><g fill="#454b59" stroke="none"><text x="72" y="60">clone, pull</text><text x="313" y="52" text-anchor="end">every</text><text x="313" y="70" text-anchor="end">change</text></g><path d="M247 108C247 40 170 90 170 6" stroke="#d92d20" stroke-dasharray="5 5"/><circle cx="207" cy="61" r="12" fill="#fff" stroke="#d92d20"/><path d="M202 56l10 10M212 56l-10 10" stroke="#d92d20"/></svg>` +
    `<div class="box"><b>Your computer</b><div class="g" style="grid-template-columns:1fr 1fr"><div class="c"><b>Project files</b><p>skill/, index.py and the rest</p></div><div class="c k"><b>Your choices</b><p>Your list, notes and trusted authors</p></div></div><div class="c" style="margin-top:10px;padding:14px 13px;border-radius:14px"><b style="font-weight:600">Downloaded skills</b><p class="p" style="font-size:13.5px">In personal/repos/, which Git ignores</p></div></div>` +
    `<svg width="386" height="64" fill="none" stroke="#9aa1b2" stroke-width="2"><path d="M193 60V6M187 13l6-7 6 7"/><text x="206" y="38" fill="#454b59" stroke="none" font-family="Inter" font-size="14" font-weight="500">at the versions in your list</text></svg>` +
    `<div class="c m"><div class="t">Skill repos on GitHub</div><p class="p">4 to start with</p></div>` +
    note('Never public:', 'index.py refuses to push your choices to a public repo, and a Git hook guards the public project.') +
    note('One gap:', 'nothing stops you from pushing to a public fork by hand.'),
  '8-files-you-use':
    head('What each file does', 'Part 1: what makes it work.') +
    files(
      'The core',
      '',
      [
        ['skill/SKILL.md', 'The one skill your agents see. How to pick, ask, add and update'],
        ['index.py', 'Makes every change: on, off, add, update, notes, undo, backup'],
        ['catalog.default.md', 'The list you start with: 92 skills from 4 repos, 6 on'],
        ['authors.default.md', 'The 20 trusted authors you start with'],
      ],
      'k',
    ) +
    files(
      'personal/',
      'Your choices. Made on your computer, never in the public project.',
      [
        ['catalog.md', 'Your list, with what is on'],
        ['authors.md', 'The authors you trust. A yes adds one'],
        ['notes/', 'Your own rules, one file per skill'],
        ['repos/', 'The downloaded skills'],
      ],
      'y',
    ) +
    files('To start', '', [
      ['README.md', 'How to install and use it, and what keeps you safe'],
      ['install.sh', 'The one command you run'],
    ]) +
    files('Rules and Git', '', [
      ['PRODUCT.md', 'What you can do with it. Every change must serve it'],
      ['AGENTS.md', 'Rules for agents that work on this project'],
      ['CLAUDE.md', 'Points Claude Code to AGENTS.md'],
      ['hooks/pre-push', 'Stops a push of your choices to the public project'],
      ['.gitignore', 'Keeps downloads and junk files out of Git'],
    ]),
  '9-docs-and-tests':
    head('What each file does', 'Part 2: docs and tests.') +
    files('docs/', '', [
      ['flows.md', 'The user flows in pictures'],
      ['diagrams/', 'These pictures, and draw.js, which draws them'],
      ['architecture.md', 'The parts, and the rules between them'],
      ['glossary.md', 'What words such as "flagged" mean here'],
      ['plan/decisions.md', 'What was settled before building'],
      ['plan/skill-index-v1.md', 'The 14 build tasks. Still describes the old layout'],
    ]) +
    files(
      'docs/adr/',
      'Why it is built this way, one decision per file.',
      [
        ['0001', 'A plain file and grep, no database'],
        ['0002', 'Keep whole repos, not single skills'],
        ['0003', 'The old layout, replaced by 0006'],
        ['0004', 'Scan when adding and updating'],
        ['0005', 'How the list is laid out'],
        ['0006', 'Your choices in the same repo, with a private copy'],
      ],
      'adr',
    ) +
    files('tests/', '147 tests, plus 15 prompts for real agents.', [
      ['test_install', 'Installing, also twice'],
      ['test_choose', 'Show, on, off, and approving flagged skills'],
      ['test_add<br>test_update<br>test_remove', 'Adding, updating and removing repos'],
      ['test_notes_undo<br>test_own', 'Notes, undo and your own skills'],
      ['test_backup<br>test_project', 'The private copy, and choices never going public'],
      ['test_malicious<br>test_failures', 'Harmful repos, and steps that fail halfway'],
      ['test_catalog<br>test_skill<br>test_docs', 'The list, the commands in SKILL.md and links in the docs'],
      ['test_end_to_end', 'Several steps in a row'],
      ['prompts.md<br>run_prompts.py', 'The 15 prompts, and the script that scores them'],
      ['helpers.py<br>fake_<wbr>skillspector.py', 'Stand-ins for GitHub and the scanner'],
    ]) +
    files('Other', '', [
      ['check.sh', 'Runs all the tests'],
      ['.claude/skills/<wbr>run-plan/SKILL.md', "Told the agent how to build version 1. You don't need it"],
    ]),
};

const fonts = 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Inter+Tight:wght@600;700&display=swap';

async function main() {
  const names = process.argv.slice(2);
  const unknown = names.filter(name => !pages[name]);
  if (unknown.length) throw new Error(`no such picture: ${unknown}. There are: ${Object.keys(pages).join(', ')}`);
  const browser = await chromium.launch();
  try {
    for (const name of names.length ? names : Object.keys(pages)) {
      const page = await browser.newPage({ viewport: { width: 430, height: 300 }, deviceScaleFactor: 2 });
      await page.setContent(
        `<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="${fonts}"><style>${css}</style>${pages[name]}`,
        { waitUntil: 'networkidle' },
      );
      await page.evaluate(() => document.fonts.ready);
      if (!(await page.evaluate(() => [...document.fonts].some(font => font.status === 'loaded'))))
        throw new Error('the font could not be loaded');
      await page.screenshot({ path: `${__dirname}/${name}.png`, fullPage: true });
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
