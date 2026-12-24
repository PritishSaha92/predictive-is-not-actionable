/* Recorded data only. Every group shares the same advantage scale. */
(function () {
  'use strict';
  const root = document.getElementById('inspector');
  const data = document.getElementById('group-data');
  if (!root || !data) return;
  const payload = JSON.parse(data.textContent);
  const groups = payload.groups.filter(g => g.n_correct > 0 && g.n_correct < 8)
    .sort((a,b) => a.energy-b.energy || (a.group_id < b.group_id ? -1 : a.group_id > b.group_id ? 1 : 0));
  const medianIndex = Math.max(0, groups.findIndex(g => g.group_id === payload.metadata.default_group_id));
  const crosses = s => !s.R && s.A < 0 && s.A_shaped > 0;
  const positive = groups.map((g,i) => g.samples.some(crosses) ? i : -1).filter(i => i >= 0);
  let index = medianIndex;
  const select = root.querySelector('#group-choice');
  const plot = root.querySelector('#group-advantages');
  const fmt = x => x === null ? 'Not defined' : Number(x).toFixed(4);
  groups.forEach((g,i) => {
    const option = document.createElement('option');
    option.value = i;
    option.textContent = `${i+1}. ${g.group_id} · ${(g.energy*100).toFixed(2)}%`;
    select.append(option);
  });

  function draw(g) {
    const w = Math.max(260, plot.clientWidth), h = 340, left = 44, right = w-18;
    const x = v => left+(v+3)/6*(right-left), zero = x(0);
    const rows = g.samples.map(s => `Rollout ${s.sample_idx+1}: binary ${fmt(s.A)}, shaped ${fmt(s.A_shaped)}.`).join(' ');
    let svg = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Normalized advantages on a fixed minus three to plus three scale. ${rows}">`;
    for (const tick of [-3,0,3]) {
      const anchor = tick === -3 ? 'start' : tick === 3 ? 'end' : 'middle';
      svg += `<line x1="${x(tick)}" x2="${x(tick)}" y1="29" y2="318" stroke="${tick === 0 ? '#819285' : '#e0e5db'}"/><text x="${x(tick)}" y="18" text-anchor="${anchor}" font-size="13" fill="#52614f">${tick > 0 ? '+' : ''}${tick}</text>`;
    }
    g.samples.forEach((s,i) => {
      const y = 46+i*36;
      svg += `<text x="2" y="${y+4}" font-size="13" fill="#354a3c">y${s.sample_idx+1} ${s.R ? '✓' : '×'}</text>`;
      for (const [key,offset,fill] of [['A',-10,'#7e9286'],['A_shaped',1,'#24634f']]) {
        const value = s[key], xx = x(value);
        if (!Number.isFinite(value) || Math.abs(value) > 3) throw new Error('Group advantage outside fixed chart scale');
        svg += `<rect data-series="${key}" data-value="${value}" x="${Math.min(zero,xx)}" y="${y+offset}" width="${Math.abs(xx-zero)}" height="8" rx="2" fill="${fill}"/>`;
      }
    });
    plot.innerHTML = svg+'</svg>';
  }

  function show() {
    const g = groups[index];
    select.value = index;
    root.querySelector('#group-identity').textContent = g.group_id;
    root.querySelector('#group-description').textContent = `${g.n_correct}/8 correct · cosine ${fmt(g.cosine)} · orthogonal energy ${(g.energy*100).toFixed(2)}% · relative change ${(g.relative*100).toFixed(2)}%`;
    const hits = g.samples.filter(crosses).map(s => s.sample_idx + 1);
    if (hits.length) {
      root.querySelector('#group-description').textContent += ' · Positive advantage on incorrect rollout' + (hits.length === 1 ? ' ' : 's ') + hits.join(', ');
    }
    draw(g);
    const body = root.querySelector('tbody');
    body.replaceChildren();
    g.samples.forEach(s => {
      const tr = document.createElement('tr');
      [s.sample_idx+1,s.R?'1 · Correct':'0 · Incorrect',fmt(s.d),fmt(s.r_shaped),fmt(s.A),fmt(s.A_shaped)].forEach(v => {
        const td = document.createElement('td'); td.textContent = v; tr.append(td);
      });
      if (crosses(s)) tr.classList.add('positive-failure');
      body.append(tr);
    });
    root.querySelector('#previous-group').disabled = index === 0;
    root.querySelector('#next-group').disabled = index === groups.length-1;
    root.dataset.groupId = g.group_id;
  }
  root.querySelector('#positive-group').addEventListener('click', () => {
    index = positive.find(i => i > index) ?? positive[0] ?? medianIndex;
    show();
  });
  select.addEventListener('change', () => { index = +select.value; show(); });
  root.querySelector('#previous-group').addEventListener('click', () => { index = Math.max(0,index-1); show(); });
  root.querySelector('#next-group').addEventListener('click', () => { index = Math.min(groups.length-1,index+1); show(); });
  root.querySelector('#median-group').addEventListener('click', () => { index = medianIndex; show(); });
  window.addEventListener('resize', () => draw(groups[index]));
  root.hidden = false;
  show();
})();
