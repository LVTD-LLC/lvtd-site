(() => {
  // Same formulas as website/mvp_cost.py. A test checks that both agree.
  function estimate(job) {
    const day = job.rate * job.hours;
    const withExtra = 1 + job.extra / 100;
    const build = job.first_days * day;
    const extra = build * job.extra / 100;
    const changes = job.changes * 12 * day;
    const running = job.fixed * 12;
    return {
      build, extra, changes, running,
      first_version: build + extra,
      total: build + extra + changes + running,
      later: job.later_days * day * withExtra,
      days: job.first_days * withExtra,
    };
  }

  if (typeof module !== 'undefined') module.exports = { estimate };
  if (typeof document === 'undefined') return;

  const form = document.querySelector('#mvp-cost');
  if (!form) return;
  const MAX_ITEMS = 30;
  const page = document.querySelector('.cost-page');
  const results = document.querySelector('#mvp-results');
  const status = document.querySelector('#mvp-status');
  const error = document.querySelector('#mvp-error');
  const list = form.querySelector('[data-items]');
  const original = list.innerHTML;
  const add = form.querySelector('[data-add]');
  const copies = results.querySelectorAll('[data-copy]');
  const copied = results.querySelector('[data-copied]');
  const rates = JSON.parse(document.querySelector('#mvp-rates').textContent);
  let announce;
  let latest = null;

  const show = (name, text) => document.querySelectorAll(`[data-out="${name}"]`).forEach((el) => { el.textContent = text; });
  const money = (value) => '$' + Math.round(value).toLocaleString('en-US');
  const number = (value) => value.toLocaleString('en-US', { maximumFractionDigits: 2 });
  const count = (value, word) => `${number(value)} ${word}${number(value) === '1' ? '' : 's'}`;
  const rows = () => [...list.children];
  const itemName = (row, index) => row.querySelector('[name="item"]').value.trim() || `Item ${index + 1}`;

  function label() {
    rows().forEach((row, index) => {
      const name = itemName(row, index);
      row.querySelector('[name="item"]').setAttribute('aria-label', `Name of item ${index + 1}`);
      row.querySelector('[name="days"]').setAttribute('aria-label', `Days for ${name}`);
      row.querySelector('[name="when"]').setAttribute('aria-label', `When to build ${name}`);
      row.querySelector('[data-remove]').setAttribute('aria-label', `Remove ${name}`);
      row.querySelector('[data-remove]').hidden = false;
    });
    add.disabled = rows().length >= MAX_ITEMS;
  }

  function read() {
    const job = { first_days: 0, later_days: 0 };
    const bad = [];
    form.querySelectorAll('input[type="number"]').forEach((input) => {
      const ok = input.value.trim() !== '' && input.checkValidity();
      input.setAttribute('aria-invalid', String(!ok));
      const hints = (input.getAttribute('aria-describedby') || '').split(' ').filter((id) => id && id !== 'mvp-error');
      if (!ok) hints.push('mvp-error');
      if (hints.length) input.setAttribute('aria-describedby', hints.join(' '));
      else input.removeAttribute('aria-describedby');
      if (!ok) bad.push(input);
      else if (input.name !== 'days') job[input.name] = input.valueAsNumber;
    });
    const items = rows().map((row, index) => ({
      name: itemName(row, index),
      days: row.querySelector('[name="days"]').valueAsNumber,
      first: row.querySelector('[name="when"]').value === 'first',
    }));
    items.forEach((item) => { job[item.first ? 'first_days' : 'later_days'] += item.days; });
    return { job, items, bad };
  }

  function update(event) {
    clearTimeout(announce);
    copied.textContent = '';
    label();
    const { job, items, bad } = read();
    error.hidden = bad.length === 0 && items.length > 0;
    const empty = !items.length;
    copies.forEach((button) => { button.disabled = bad.length > 0 || empty; });
    page.classList.toggle('cost-stale', bad.length > 0 || empty);
    if (bad.length) {
      latest = null;
      const input = bad[0];
      const name = input.getAttribute('aria-label') || input.labels[0].querySelector('span').textContent;
      const message = `${name}: enter a number from ${Number(input.min).toLocaleString('en-US')} to ${Number(input.max).toLocaleString('en-US')}. The results will update when it's fixed.`;
      // Rewriting the same text would make screen readers repeat it.
      if (error.textContent !== message) error.textContent = message;
      return;
    }
    if (empty) {
      latest = null;
      error.textContent = 'Add an item to see an estimate.';
      return;
    }
    error.textContent = '';
    const result = estimate(job);
    latest = { job, items, result };
    ['build', 'extra', 'changes', 'running', 'first_version', 'total', 'later'].forEach((key) => show(key, money(result[key])));
    ['build', 'extra', 'changes', 'running'].forEach((key) => {
      results.querySelector(`[data-bar="${key}"]`).style.width = `${result.total ? 100 * result[key] / result.total : 0}%`;
    });
    show('days', count(result.days, 'day'));
    show('weeks', count(result.days / 5, 'week'));
    rates.forEach((entry) => {
      const other = estimate({ ...job, rate: entry.hourly });
      show(`first-${entry.id}`, money(other.first_version));
      show(`total-${entry.id}`, money(other.total));
    });
    if (event) {
      announce = setTimeout(() => {
        status.textContent = `First version: ${money(result.first_version)}. With a year of changes and hosting: ${money(result.total)}.`;
      }, 1000);
    }
  }

  function asText({ job, items, result }, withNumbers) {
    const part = (first) => items.filter((item) => item.first === first)
      .map((item) => (withNumbers ? `- ${item.name}: ${count(item.days, 'day')}` : `- ${item.name}`));
    const none = ['- Nothing yet'];
    const inFirst = part(true);
    const later = part(false);
    if (!withNumbers) {
      return ['First version:', ...(inFirst.length ? inFirst : none), '', 'Later:', ...(later.length ? later : none)].join('\n');
    }
    return [
      `First version, ${count(job.first_days, 'day')}:`, ...(inFirst.length ? inFirst : none), '',
      `Later, ${count(job.later_days, 'day')}:`, ...(later.length ? later : none), '',
      `Rate: $${number(job.rate)} an hour, ${count(job.hours, 'hour')} a day`,
      `Extra for surprises: ${number(job.extra)}%`,
      `Changes after launch: ${count(job.changes, 'day')} a month`,
      `Hosting and tools: $${number(job.fixed)} a month`, '',
      `First version: ${money(result.first_version)}`,
      `With a year of changes and hosting: ${money(result.total)}`,
      `The "later" list would add: ${money(result.later)}`, '',
      'An estimate, not a quote. Made with https://lvtd.dev/mvp-cost-calculator/',
    ].join('\n');
  }

  list.addEventListener('click', (event) => {
    const button = event.target.closest('[data-remove]');
    if (!button) return;
    const row = button.closest('li');
    const next = row.nextElementSibling || row.previousElementSibling;
    row.remove();
    update(event);
    // Not the next Remove button: a double press would delete two items.
    (next ? next.querySelector('[name="item"]') : add).focus();
  });
  add.addEventListener('click', (event) => {
    if (rows().length >= MAX_ITEMS) return;
    const holder = document.createElement('ul');
    holder.innerHTML = original;
    const row = holder.firstElementChild;
    row.querySelector('[name="item"]').value = '';
    row.querySelector('[name="days"]').value = '1';
    row.querySelector('[name="when"]').value = 'first';
    list.append(row);
    update(event);
    row.querySelector('[name="item"]').focus();
  });
  copies.forEach((button) => button.addEventListener('click', async () => {
    if (!latest) return;
    try {
      await navigator.clipboard.writeText(asText(latest, button.dataset.copy === 'estimate'));
      copied.textContent = 'Copied. Paste it into an email or a document.';
    } catch {
      copied.textContent = "Your browser didn't allow copying. Select the text on the page instead.";
    }
  }));
  form.addEventListener('submit', (event) => event.preventDefault());
  form.addEventListener('input', update);
  form.addEventListener('reset', (event) => {
    list.innerHTML = original;
    setTimeout(update, 0, event);
  });
  form.querySelector('[type="reset"]').hidden = false;
  add.hidden = false;
  results.querySelector('[data-actions]').hidden = false;
  form.querySelector('[data-bar-link]').hidden = false;
  update();
})();
