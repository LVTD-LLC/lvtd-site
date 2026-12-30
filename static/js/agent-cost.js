(() => {
  // Same formulas as website/agent_cost.py. A test checks that both agree.
  function runCost(model, job, cache) {
    const grows = job.added + job.written;
    let total = 0;
    for (let step = 0; step < job.steps; step++) {
      const context = job.start + step * grows;
      const p = model.long_over && context > model.long_over ? model.long_prices : model.prices;
      if (cache) {
        const fresh = step ? grows : job.start;
        total += (context - fresh) * p.read + fresh * p.write;
      } else {
        total += context * p.input;
      }
      total += job.written * p.output;
    }
    return total / 1e6;
  }

  function month(run, job) {
    const perMinute = job.rate / 60;
    const byHand = job.runs * job.hand * perMinute;
    const model = run * job.runs;
    const check = job.runs * job.check * perMinute;
    const redo = byHand * job.redo / 100;
    const paidMinutes = job.runs * perMinute;
    return {
      run, model, check, redo, fixed: job.fixed,
      agent: model + check + redo + job.fixed,
      by_hand: byHand,
      break_even: paidMinutes ? (byHand - model - redo - job.fixed) / paidMinutes : null,
    };
  }

  if (typeof module !== 'undefined') module.exports = { runCost, month };
  if (typeof document === 'undefined') return;

  const form = document.querySelector('#agent-cost');
  if (!form) return;
  const models = JSON.parse(document.querySelector('#agent-models').textContent);
  const page = document.querySelector('.cost-page');
  const results = document.querySelector('#agent-results');
  const status = document.querySelector('#agent-status');
  let announce;
  const error = document.querySelector('#agent-error');
  const custom = form.querySelector('[data-custom]');
  const out = (name) => document.querySelectorAll(`[data-out="${name}"]`);
  const show = (name, text) => out(name).forEach((el) => { el.textContent = text; });
  const money = (value, digits = 2) => '$' + value.toLocaleString('en-US', {
    minimumFractionDigits: digits, maximumFractionDigits: digits,
  });
  const perRun = (value) => (value > 0 && value < 0.001 ? 'under $0.001' : money(value, value < 1 ? 3 : 2));
  const perMonth = (value) => (value > 0 && value < 0.01 ? 'under $0.01' : money(value));

  function read() {
    const values = {};
    const bad = [];
    form.querySelectorAll('input[type="number"]').forEach((input) => {
      if (input.closest('[hidden]')) return;
      const ok = input.value.trim() !== '' && input.checkValidity();
      input.setAttribute('aria-invalid', String(!ok));
      const hints = (input.getAttribute('aria-describedby') || '').split(' ').filter((id) => id && id !== 'agent-error');
      if (!ok) hints.push('agent-error');
      if (hints.length) input.setAttribute('aria-describedby', hints.join(' '));
      else input.removeAttribute('aria-describedby');
      if (ok) values[input.name] = input.valueAsNumber;
      else bad.push(input);
    });
    return { values, bad };
  }

  function update(event) {
    clearTimeout(announce);
    const other = form.elements.model.value === 'other';
    custom.hidden = !other;
    const { values: job, bad } = read();
    error.hidden = bad.length === 0;
    page.classList.toggle('cost-stale', bad.length > 0);
    if (bad.length) {
      const input = bad[0];
      const name = input.labels[0].querySelector('span').textContent;
      const whole = input.step === '1' ? 'a whole number' : 'a number';
      const message = `${name}: enter ${whole} from ${Number(input.min).toLocaleString('en-US')} to ${Number(input.max).toLocaleString('en-US')}. The results will update when it's fixed.`;
      // Rewriting the same text would make screen readers repeat it.
      if (error.textContent !== message) error.textContent = message;
      return;
    }
    error.textContent = '';
    const cache = form.elements.cache.checked;
    const model = other
      ? { prices: { input: job.p_input, read: job.p_read, write: job.p_write, output: job.p_output } }
      : models.find((entry) => entry.id === form.elements.model.value);
    const result = month(runCost(model, job, cache), job);
    show('run', perRun(result.run));
    ['model', 'check', 'redo', 'fixed', 'agent', 'by_hand'].forEach((key) => show(key, perMonth(result[key])));
    ['model', 'check', 'redo', 'fixed'].forEach((key) => {
      results.querySelector(`[data-bar="${key}"]`).style.width = `${result.agent ? 100 * result[key] / result.agent : 0}%`;
    });
    const difference = result.by_hand - result.agent;
    show('difference_label', difference >= 0 ? 'Agent costs less by' : 'Agent costs more by');
    show('difference', perMonth(Math.abs(difference)));
    let note = '';
    if (result.break_even === null) note = 'Add runs and an hourly cost to compare the agent with doing the work by hand.';
    else if (Math.abs(result.break_even) < 1e-9) note = 'At these numbers the agent only breaks even, and only if nobody checks it.';
    else if (result.break_even < 0) note = 'At these numbers the agent costs more than doing the work by hand, even if nobody checks it.';
    else note = `The agent stops saving money when checking takes more than ${result.break_even < 0.1 ? 'a few seconds' : `${result.break_even.toFixed(1)} minutes`} a run.`;
    show('break_even', note);
    results.querySelector('[data-long]').hidden = job.start + (job.steps - 1) * (job.added + job.written) <= 1e6;
    models.forEach((entry) => {
      show(`cached-${entry.id}`, perMonth(runCost(entry, job, true) * job.runs));
      show(`uncached-${entry.id}`, perMonth(runCost(entry, job, false) * job.runs));
    });
    if (event) {
      announce = setTimeout(() => {
        status.textContent = `With the agent: ${perMonth(result.agent)} a month. By hand: ${perMonth(result.by_hand)}.`;
      }, 1000);
    }
  }

  form.addEventListener('submit', (event) => event.preventDefault());
  form.addEventListener('input', update);
  form.addEventListener('reset', (event) => setTimeout(update, 0, event));
  form.querySelector('[type="reset"]').hidden = false;
  update();
})();
