(() => {
  const MAX = 2000;
  const INDEX_FILE = /\/(index|default)\.(s?html?|php|aspx?|jsp|cfm)$/i;
  const EXTENSION = /\.(s?html?|php|aspx?|jsp|cfm)$/i;
  const STOP = new Set('a an and are at by for from how in is it my of on or our the to what with your'.split(' '));

  const noWww = (host) => host.replace(/^www\./, '');
  const trim = (path) => path.replace(/\/+$/, '') || '/';
  const encode = (path) => path.split('/').map((part) => encodeURIComponent(part).replace(/%(3A|40|2C|2B|3D|26|3B|21)/g, decodeURIComponent)).join('/');

  // One address, split up. Paths are kept decoded so that two spellings of one address match.
  function parse(text) {
    let line = text.trim();
    if (!line) return null;
    if (/^[\w-]+(\.[\w-]+)+(:\d+)?\//.test(line)) line = `https://${line}`;
    if (!/^(https?:\/\/|\/(?!\/))/i.test(line)) return { text, bad: true };
    try {
      const full = /^http/i.test(line);
      const url = new URL(line, 'https://relative.invalid');
      const path = decodeURIComponent(url.pathname);
      if (/[\u0000-\u001f\u007f\\]/.test(path) || path.includes('//')) return { text, bad: true };
      if (!/^[a-z0-9.-]+(:\d+)?$/.test(url.host)) return { text, bad: true };
      const clean = (part) => part.replace(/\\/g, '%5C').replace(/"/g, '%22');
      return { text, path, host: full ? url.host : '', origin: full ? url.origin : '', query: clean(url.search), hash: clean(url.hash) };
    } catch {
      return { text, bad: true };
    }
  }

  function readList(text, old = false) {
    const result = { items: [], bad: [], repeats: 0, columns: 0, commas: 0, index: /<sitemapindex[\s>]/i.test(text), over: false };
    let lines = text.split(/\r?\n/);
    if (/<loc>/i.test(text)) {
      const inside = [...text.matchAll(/<loc>\s*(?:<!\[CDATA\[)?([\s\S]*?)(?:\]\]>)?\s*<\/loc>/gi)].map((match) => match[1]
        .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, '&'));
      // People add pages by hand above or below a pasted sitemap.
      const outside = text.replace(/<url>[\s\S]*?<\/url>/gi, '\n').replace(/<loc>[\s\S]*?<\/loc>/gi, '\n').replace(/<[^>]*>/g, '\n');
      lines = [...inside, ...outside.split(/\r?\n/)];
    }
    const seen = new Set();
    for (const line of lines) {
      const cells = line.split('\t').map((part) => part.trim()).filter(Boolean);
      const readable = cells.find((part) => !parse(part).bad);
      const item = parse(readable || cells[0] || '');
      if (!item) continue;
      // Everything after # stays in the browser, so a server can't redirect it.
      if (item.bad || (old && /^#[/!]/.test(item.hash))) { result.bad.push(line.trim()); continue; }
      if (cells.length > 1) result.columns += 1;
      if (/,/.test(item.text)) result.commas += 1;
      const key = noWww(item.host) + trim(item.path) + item.query;
      if (seen.has(key)) { result.repeats += 1; continue; }
      if (result.items.length >= MAX) { result.over = true; break; }
      seen.add(key);
      result.items.push(item);
    }
    return result;
  }

  const plain = (path) => trim(trim(trim(path).replace(INDEX_FILE, '/')).replace(EXTENSION, '').toLowerCase());
  const pageName = (path) => plain(path).split('/').pop();
  const words = (path) => new Set((plain(path).match(/[\p{L}\p{N}]+/gu) || [])
    .filter((word) => !STOP.has(word) && !/^(\d{1,2}|19\d\d|20\d\d)$/.test(word))
    .map((word) => (word.length > 3 ? word.replace(/s$/, '') : word)));

  function group(items, keyOf) {
    const map = new Map();
    items.forEach((item) => {
      const key = keyOf(item);
      if (key) map.set(key, [...(map.get(key) || []), item]);
    });
    return map;
  }

  // Each old address gets a new one and the reason for it. "sure" is false for guesses.
  function match(oldItems, newItems) {
    const exact = group(newItems, (item) => item.path);
    const bySlash = group(newItems, (item) => trim(item.path));
    const byPlain = group(newItems, (item) => plain(item.path));
    const byName = group(newItems, (item) => pageName(item.path));
    const newWords = new Map(newItems.map((item) => [item, words(item.path)]));
    const byWord = new Map();
    newWords.forEach((set, item) => set.forEach((word) => byWord.set(word, [...(byWord.get(word) || []), item])));
    const weight = new Map([...byWord].map(([word, list]) => [word, Math.log(1 + newItems.length / list.length)]));
    const unknown = Math.log(1 + newItems.length);
    const total = (list) => [...list].reduce((sum, word) => sum + (weight.get(word) ?? unknown), 0);
    const alike = (a, b) => {
      const common = total([...a].filter((word) => b.has(word)));
      return common / (total(a) + total(b) - common || 1);
    };
    const newNames = new Map(newItems.map((item) => [item, words(pageName(item.path))]));
    const site = newItems.find((item) => item.host) || { host: '', origin: '' };
    const home = [{ path: '/', host: site.host, origin: site.origin, query: '', hash: '' }];

    return oldItems.map((from) => {
      const found = (item, why, sure = true) => ({ from, to: item, why, sure });
      const moves = (item) => Boolean(from.host && item.host && noWww(from.host) !== noWww(item.host));
      if (from.query) return { from, to: null, why: 'query', sure: false };
      // With several sites in the new list, prefer the one the old page was on.
      const pick = (items) => items.find((item) => noWww(item.host) === noWww(from.host)) || items[0];
      const same = exact.get(from.path) || (from.path === '/' && home);
      if (same) return found(pick(same), moves(pick(same)) ? 'domain' : 'same', same.length === 1 || !moves(pick(same)));
      const slash = bySlash.get(trim(from.path));
      if (slash) return found(pick(slash), moves(pick(slash)) ? 'domain' : 'slash', slash.length === 1 || !moves(pick(slash)));
      const spelling = byPlain.get(plain(from.path)) || [];
      if (spelling.length === 1) return found(spelling[0], 'spelling');
      if (plain(from.path) === '/') return found(home[0], 'spelling');
      // The same name in another folder can be another page, such as /fr/contact and /en/contact.
      const named = byName.get(pageName(from.path)) || [];
      if (named.length === 1) return found(named[0], 'name', false);

      const mine = words(from.path);
      const myName = words(pageName(from.path));
      const close = new Set();
      mine.forEach((word) => {
        const list = byWord.get(word) || [];
        // A word on hundreds of pages says little about which page this is.
        if (list.length <= 200) list.forEach((item) => close.add(item));
      });
      let best = null; let top = 0; let second = 0;
      close.forEach((item) => {
        const score = Math.max(alike(mine, newWords.get(item)), alike(myName, newNames.get(item)));
        if (score > top) { second = top; top = score; best = item; } else if (score > second) second = score;
      });
      if (best && top >= 0.4 && top > second) return found(best, 'words', false);
      if (plain(from.path) === '/home') return found(home[0], 'words', false);
      return { from, to: null, why: 'none', sure: false };
    });
  }

  const needsRule = (row) => !['same', 'slash'].includes(row.why);

  // Finds rows that can't become a rule yet, and why.
  function check(rows) {
    const sources = new Map();
    rows.forEach((row) => { if (row.to && !row.from.query && needsRule(row)) sources.set(trim(row.from.path), row); });
    const problems = new Map();
    sources.forEach((row) => {
      if (row.to.host && row.from.host && noWww(row.to.host) !== noWww(row.from.host)) return;
      const path = trim(row.to.path);
      if (path === trim(row.from.path)) problems.set(row, 'loop');
      else if (sources.has(path)) problems.set(row, 'chain');
    });
    return problems;
  }

  const quote = (text) => `"${text.replace(/"/g, '\\"')}"`;
  const regex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  // nginx only keeps the address a visitor asked for in its raw form, where
  // browsers may or may not have percent-encoded some characters.
  const rawRegex = (path) => [...new TextEncoder().encode(path)].map((byte) => {
    const char = String.fromCharCode(byte);
    if (/[\w./-]/.test(char)) return regex(char);
    const code = `%${byte.toString(16).padStart(2, '0').replace(/[a-f]/g, (digit) => `[${digit.toUpperCase()}${digit}]`)}`;
    return byte > 32 && byte < 127 ? `(?:${code}|${regex(char)})` : code;
  }).join('');
  const cell = (text) => {
    // A leading =, +, - or @ would run as a formula in a spreadsheet.
    const safe = /^[=+\-@]/.test(text) ? `'${text}` : text;
    return /[",\n]/.test(safe) ? `"${safe.replace(/"/g, '""')}"` : safe;
  };
  const variants = (path) => (path === '/' ? ['/'] : [trim(path), `${trim(path)}/`]);

  const isAway = ({ from, to }) => Boolean(to.host && (!from.host || noWww(to.host) !== noWww(from.host)));

  // Website builders get a path when the domain stays the same.
  function target(row, short) {
    const { to } = row;
    const start = (short ? isAway(row) : to.origin) ? to.origin : '';
    return start + (encode(to.path) + to.query + to.hash).replace(/\$/g, '%24');
  }

  const FORMATS = {
    // Both servers look again at addresses they rewrite themselves, such as
    // /about to /about.html. These rules only act on what the visitor asked for.
    apache: {
      file: 'redirects.htaccess',
      head: 'RewriteEngine On',
      line: (row) => `RewriteCond %{ENV:REDIRECT_STATUS} ^$\nRewriteRule ^/?${regex(trim(row.from.path).slice(1)).replace(/ /g, '\\x20').replace(/"/g, '\\x22')}${row.from.path === '/' ? '$' : '/?$'} ${target(row).replace(/%/g, '\\%')} [R=301,L,NE,NS${row.to.query ? ',QSA' : ''}]`,
    },
    nginx: {
      file: 'redirects.conf',
      line: (row) => {
        const [address, hash = ''] = target(row).split(/(?=#)/);
        return `if ($request_uri ~ ${quote(`^${rawRegex(trim(row.from.path))}${row.from.path === '/' ? '' : '/?'}(?:\\?|$)`)}) { return 301 ${quote(address + (row.to.query ? '' : '$is_args$args') + hash)}; }`;
      },
    },
    files: {
      file: '_redirects',
      line: (row) => variants(row.from.path).map((path) => `${encode(path)} ${target(row, true)} 301`).join('\n'),
    },
    wordpress: {
      file: 'redirects-wordpress.csv',
      line: (row) => [encode(row.from.path), target(row, true), '0', '301'].map(cell).join(','),
    },
    squarespace: {
      file: 'redirects-squarespace.txt',
      line: (row) => `${encode(trim(row.from.path))} -> ${target(row, true)} 301`,
    },
    shopify: {
      file: 'redirects-shopify.csv',
      head: 'Redirect from,Redirect to',
      line: (row) => [encode(trim(row.from.path)), target(row, true)].map(cell).join(','),
    },
  };

  const WHY = {
    same: 'Same path', slash: 'Only the final slash differs', domain: 'Same page, new domain',
    spelling: 'Same page, new spelling', name: 'Same page name', words: 'Similar words',
    none: 'No match', query: 'Has a question mark', edited: 'Your choice',
  };

  // Rows a format can't express safely, and why.
  function blocked(row, format, problems) {
    const { from, to } = row;
    if (from.query) return 'query';
    if (!to) return 'none';
    if (problems.has(row)) return problems.get(row);
    const caseOnly = !isAway(row) && trim(from.path).toLowerCase() === trim(to.path).toLowerCase();
    if (format === 'wordpress' && caseOnly) return 'capitals';
    if (format === 'files' && INDEX_FILE.test(trim(from.path))) return 'index';
    if (format === 'files' && /\*|\/:/.test(from.path)) return 'pattern';
    if (format === 'squarespace' && (from.path === '/' || /[[\]?&#]/.test(from.path) || to.query || to.hash)) return 'pattern';
    return null;
  }

  function build(rows, format) {
    const problems = check(rows);
    const left = [];
    const lines = [];
    const used = new Set();
    let guesses = 0;
    rows.filter(needsRule).forEach((row) => {
      const path = trim(row.from.path);
      const reason = blocked(row, format, problems) || (used.has(path) ? 'clash' : null);
      if (reason) left.push({ row, reason });
      else {
        used.add(path);
        if (!row.sure) guesses += 1;
        lines.push(FORMATS[format].line(row));
      }
    });
    const head = FORMATS[format].head;
    return { count: lines.length, guesses, left, text: lines.length ? `${[head, ...lines].filter(Boolean).join('\n')}\n` : '' };
  }

  function sheet(rows) {
    return `${[['Old address', 'New address', 'Reason', 'Check by hand'], ...rows.map((row) => [
      row.from.text.trim(), row.to ? target(row) : '', WHY[row.why], row.sure ? '' : 'yes',
    ])].map((line) => line.map(cell).join(',')).join('\n')}\n`;
  }

  if (typeof module !== 'undefined') module.exports = { parse, readList, match, check, build, sheet, needsRule, WHY, FORMATS };
  if (typeof document === 'undefined') return;

  const form = document.querySelector('#redirect-form');
  if (!form) return;
  const PAGE = 50;
  const results = document.querySelector('#redirect-results');
  const list = results.querySelector('[data-rows]');
  const more = results.querySelector('[data-more]');
  const format = results.querySelector('#redirect-format');
  const output = results.querySelector('#redirect-output');
  const notes = results.querySelector('[data-notes]');
  const error = document.querySelector('#redirect-error');
  const status = results.querySelector('[data-status]');
  const actions = results.querySelectorAll('[data-copy], [data-save="rules"]');
  const out = (name) => results.querySelector(`[data-out="${name}"]`);
  const plural = (count, one, many) => `${count.toLocaleString('en-US')} ${count === 1 ? one : many}`;
  const LEFT = {
    none: (n) => `${plural(n, 'address has', 'addresses have')} no new address yet.`,
    query: (n) => `${plural(n, 'address has', 'addresses have')} a question mark, so a developer has to write ${n === 1 ? 'that rule' : 'those rules'}.`,
    loop: (n) => `${plural(n, 'address points back to itself', 'addresses point back to themselves')}.`,
    chain: (n) => `${plural(n, 'address points', 'addresses point')} to an old address that redirects again. Use the final address.`,
    index: (n) => `${plural(n, 'address ends', 'addresses end')} in an index file, such as index.html. A rule in this format could send visitors in circles.`,
    pattern: (n) => `${plural(n, 'address', 'addresses')} can't be written in this format.`,
    capitals: (n) => `${plural(n, 'address', 'addresses')} where only capital letters changed. If the plugin ignores capitals, a rule could send visitors in circles.`,
    clash: (n) => `${plural(n, 'address has', 'addresses have')} the same path as a page on another of your old domains.`,
  };
  let rows = [];
  let order = [];
  let shown = 0;
  let inputNotes = [];
  let choices = new Map();
  let site = '';
  let manyHosts = false;

  const label = (item) => (manyHosts ? item.origin : '') + encode(item.path) + item.query;

  function describe(row, problems) {
    const problem = problems.get(row);
    if (problem === 'loop') return ['Points back to itself', true];
    if (problem === 'chain') return ['Points to an address that redirects again', true];
    if (row.from.query) return ['Has a question mark: needs a rule written by hand', true];
    if (!row.to) return ['No match: choose a page or leave it empty', true];
    return [WHY[row.why] + (row.sure ? '' : ': please check'), !row.sure];
  }

  function rowElement(row, index) {
    const item = document.createElement('li');
    const from = document.createElement('code');
    const input = document.createElement('input');
    const reason = document.createElement('small');
    from.textContent = label(row.from);
    input.type = 'text';
    input.value = row.to ? target(row, true) : '';
    input.placeholder = 'No new address';
    input.spellcheck = false;
    input.autocapitalize = 'off';
    input.setAttribute('list', 'redirect-pages');
    input.setAttribute('aria-label', `New address for ${label(row.from)}`);
    reason.id = `redirect-why-${index}`;
    input.setAttribute('aria-describedby', reason.id);
    input.addEventListener('change', () => {
      const typed = input.value.trim();
      // A path typed on its own belongs to the new site.
      const to = typed ? parse(/^\/(?!\/)/.test(typed) ? site + typed : typed) : null;
      const bad = Boolean(to && to.bad);
      input.setAttribute('aria-invalid', String(bad));
      row.to = bad ? null : to;
      row.why = row.to ? 'edited' : 'none';
      row.sure = Boolean(row.to);
      row.wrong = bad;
      if (row.to) input.value = target(row, true);
      if (bad) choices.delete(label(row.from)); else choices.set(label(row.from), row.to);
      refresh();
    });
    row.reason = reason;
    item.append(from, input, reason);
    return item;
  }

  function showMore() {
    const start = shown;
    shown = Math.min(order.length, shown + PAGE);
    list.append(...order.slice(start, shown).map((row, i) => rowElement(row, start + i)));
    more.hidden = shown >= order.length;
    more.textContent = `Show ${Math.min(PAGE, order.length - shown)} more`;
  }

  function refresh() {
    const problems = check(rows);
    order.slice(0, shown).forEach((row) => {
      const [text, warn] = row.wrong ? ['Start the address with / or https://', true] : describe(row, problems);
      row.reason.textContent = text;
      row.reason.classList.toggle('redirect-warn', warn);
    });
    const result = build(rows, format.value);
    out('rules').textContent = result.count.toLocaleString('en-US');
    out('check').textContent = order.filter((row) => !row.sure || problems.has(row)).length.toLocaleString('en-US');
    out('same').textContent = (rows.length - order.length).toLocaleString('en-US');
    output.value = result.text;
    actions.forEach((button) => { button.disabled = !result.count; });
    const counts = {};
    result.left.forEach(({ reason }) => { counts[reason] = (counts[reason] || 0) + 1; });
    const home = order.filter((row) => row.to && row.to.path === '/' && plain(row.from.path) !== '/').length;
    const lines = Object.entries(counts).map(([reason, n]) => `Left out: ${LEFT[reason](n)}`);
    if (result.guesses) lines.push(`The rules include ${plural(result.guesses, 'match', 'matches')} marked "please check".`);
    if (home > 1) lines.push(`${home} old pages go to the homepage. Google may treat that as a missing page, so pick a closer match where there is one.`);
    notes.replaceChildren(...[...inputNotes, ...lines].map((text) => {
      const item = document.createElement('li');
      item.textContent = text;
      return item;
    }));
    results.querySelectorAll('[data-help]').forEach((help) => { help.hidden = help.dataset.help !== format.value; });
    status.textContent = '';
  }

  function inputProblem(name, data) {
    if (data.index) return `The ${name} list is a sitemap that points to other sitemaps. Open those and paste their contents instead.`;
    if (data.items.length) return '';
    return data.bad.length ? `The ${name} list has no addresses we can read. Start each line with / or https://.` : `Paste the ${name} addresses first.`;
  }

  function run(announce) {
    const before = readList(form.elements.old.value, true);
    const after = readList(form.elements.new.value);
    const problems = [['old', before], ['new', after]].map(([name, data]) => [name, inputProblem(name, data)]);
    problems.forEach(([name, text]) => form.elements[name].setAttribute('aria-invalid', String(Boolean(text))));
    const first = problems.find(([, text]) => text);
    error.hidden = !first;
    error.textContent = first ? first[1] : '';
    results.hidden = Boolean(first);
    if (first) {
      if (announce) form.elements[first[0]].focus();
      return;
    }
    const hosts = new Set(before.items.filter((item) => item.host).map((item) => noWww(item.host)));
    manyHosts = hosts.size > 1;
    site = (after.items.find((item) => item.host) || { origin: '' }).origin;
    rows = match(before.items, after.items);
    rows.forEach((row) => {
      const key = label(row.from);
      if (!choices.has(key) || !needsRule(row)) return;
      row.to = choices.get(key);
      row.why = row.to ? 'edited' : 'none';
      row.sure = Boolean(row.to);
    });
    order = rows.filter(needsRule).sort((a, b) => Number(a.sure) - Number(b.sure));
    inputNotes = [];
    [['old', before], ['new', after]].forEach(([name, data]) => {
      if (data.bad.length) inputNotes.push(`Skipped ${plural(data.bad.length, 'line', 'lines')} in the ${name} list that we can't use, starting with "${data.bad[0].slice(0, 80)}".`);
      if (data.columns) inputNotes.push(`${plural(data.columns, 'line', 'lines')} in the ${name} list had more than one column. We used the first address in each.`);
      if (data.commas) inputNotes.push(`${plural(data.commas, 'address', 'addresses')} in the ${name} list ${data.commas === 1 ? 'contains' : 'contain'} a comma. If you pasted a CSV file, paste only the column with the addresses.`);
      if (data.repeats) inputNotes.push(`Skipped ${plural(data.repeats, 'repeated address', 'repeated addresses')} in the ${name} list.`);
      if (data.over) inputNotes.push(`Only the first ${MAX.toLocaleString('en-US')} ${name} addresses are used. Do the rest in a second round.`);
    });
    if (site && !hosts.size) inputNotes.push("The old addresses have no domain, so we assume it isn't changing. If it is, paste the full old addresses, starting with https://.");
    if (/(^|\/\/|[.-])(staging|stage|dev|test|preview|localhost)([.:-]|$)/.test(site)) inputNotes.push(`The new addresses are on ${site}, which looks like a test site. Use the final domain before you publish the rules.`);
    if (manyHosts) inputNotes.push('The old list has more than one domain. The rules only look at the part after the domain, so make a separate list for each one.');
    if (rows.some((row) => row.why === 'domain')) inputNotes.push("You're changing domains. Put these rules on the old domain only. On the new one they would send visitors in circles.");
    const pages = document.querySelector('#redirect-pages');
    pages.replaceChildren(...after.items.map((item) => {
      const option = document.createElement('option');
      option.value = target({ from: before.items[0], to: item }, true);
      return option;
    }));
    list.replaceChildren();
    shown = 0;
    showMore();
    results.querySelector('[data-none]').hidden = order.length > 0;
    refresh();
    if (announce) {
      results.querySelector('h2').focus();
      status.textContent = `${plural(order.length, 'address needs', 'addresses need')} a redirect.`;
    }
  }

  function save(name, text) {
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' }));
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }

  form.addEventListener('submit', (event) => { event.preventDefault(); run(true); });
  form.addEventListener('reset', () => { choices = new Map(); setTimeout(run, 0); });
  form.querySelector('[data-clear]').addEventListener('click', () => {
    choices = new Map();
    form.elements.old.value = '';
    form.elements.new.value = '';
    results.hidden = true;
    error.hidden = true;
    form.elements.old.focus();
  });
  more.addEventListener('click', () => {
    const next = shown;
    showMore();
    refresh();
    list.children[next].querySelector('input').focus();
  });
  format.addEventListener('change', refresh);
  results.querySelector('[data-copy]').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(output.value);
      status.textContent = 'Copied.';
    } catch {
      output.select();
      status.textContent = "Your browser didn't allow copying. The rules are selected, so you can copy them yourself.";
    }
  });
  results.querySelector('[data-save="rules"]').addEventListener('click', () => save(FORMATS[format.value].file, output.value));
  results.querySelector('[data-save="sheet"]').addEventListener('click', () => save('redirect-map.csv', `\ufeff${sheet(rows)}`));
  form.querySelectorAll('button[hidden]').forEach((button) => { button.hidden = false; });
  run();
})();
