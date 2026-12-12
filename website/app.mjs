import { review } from './engine.mjs';
const $ = id => document.getElementById(id);
const names = ['China', 'Russia', 'DRC', 'South Africa', 'Australia', 'Japan', 'South Korea', 'USA'];
const codes = ['CHN', 'RUS', 'DRC', 'ZAF', 'AUS', 'JPN', 'KOR', 'USA'];
const ruleNames = { proportional: 'Proportional', minimum: 'Minimum', known_maximum: 'Known maximum', extreme_maximum: 'Extreme maximum', stage_cap_sensitivity: 'Authored stage-cap sensitivity' };
const unknown = new Set(['Missing Refined Material Trade', 'Unknown Raw Material Source_mine', 'Unaccounted for Additional Refining Production', 'Trade from countries with no refining', 'Trade from countries with no mining']);
let data, mask = 56, opened = false, timer = null, stage = -1, undo = '', textScale = 0;
const pct = x => { const rounded = (100 * x).toFixed(2); return `${rounded === '-0.00' ? '0.00' : rounded}%`; };
const checked = name => document.querySelector(`input[name="${name}"]:checked`).value;
const rule = () => checked('rule') === 'extreme_maximum' && $('sensitivity').checked ? 'stage_cap_sensitivity' : checked('rule');
const current = () => review(data, checked('chemistry'), rule(), mask, $('notes').value);
function stop() { clearInterval(timer); timer = null; $('network').removeAttribute('data-playing'); $('trace').textContent = 'Trace stages'; }
function groupChanged(newMask) { stop(); stage = -1; mask = newMask; render(true); }
function render(announce = false) {
  const plan = current();
  $('countries').replaceChildren(...data.countries.map((country, j) => {
    const label = document.createElement('label'); label.className = 'country';
    const input = document.createElement('input'); input.type = 'checkbox'; input.checked = !!(mask >> j & 1); input.setAttribute('aria-label', `Include ${names[j]}`);
    const text = document.createElement('span'); text.textContent = names[j]; const code = document.createElement('small'); code.textContent = codes[j]; text.append(code);
    input.addEventListener('change', () => { groupChanged(mask ^ (1 << j)); $('countries').querySelectorAll('input')[j].focus(); }); label.append(input, text); return label;
  }));
  $('sensitivity-controls').hidden = checked('rule') !== 'extreme_maximum';
  $('joint-value').textContent = pct(plan.exact_joint_index);
  $('group-description').textContent = plan.countries.length ? plan.countries.map(c => names[data.countries.indexOf(c)]).join(' + ') : 'No focal countries selected.';
  $('limiting').textContent = `${checked('chemistry') === 'NCM' ? 'NMC' : 'LFP'} · ${ruleNames[rule()]} · limiting mineral: ${plan.limiting_mineral}`;
  $('largest-value').textContent = pct(plan.largest_singleton_shortcut); $('sum-value').textContent = pct(plan.clipped_sum_shortcut);
  const diff = 100 * plan.clipped_sum_minus_exact;
  $('error-reading').textContent = Math.abs(diff) < 1e-8 ? 'The clipped sum agrees for this group.' : `The clipped sum ${diff > 0 ? 'overstates' : 'understates'} the joint index by ${Math.abs(diff).toFixed(2)} percentage points.`;
  const selected = plan.shapley_allocation_for_chosen_group.filter(r => r.selected);
  $('allocation').replaceChildren(...(selected.length ? selected.map(row => {
    const div = document.createElement('div'); div.className = 'allocation-row';
    const name = document.createElement('span'); name.textContent = names[data.countries.indexOf(row.country)];
    const track = document.createElement('span'); track.className = 'track'; const fill = document.createElement('span'); fill.className = 'fill'; fill.style.width = `${Math.max(0, Math.min(100, row.value * 100))}%`; track.append(fill);
    const value = document.createElement('strong'); value.textContent = pct(row.value); div.append(name, track, value); return div;
  }) : [Object.assign(document.createElement('p'), { textContent: 'Select a country to allocate its group’s index.' })]));
  $('case-values').replaceChildren(...['proportional', 'minimum', 'known_maximum', 'extreme_maximum'].map(r => {
    const div = document.createElement('div'); div.className = 'case-row'; const name = document.createElement('span'); name.textContent = ruleNames[r]; const value = document.createElement('strong'); value.textContent = pct(data.games.find(g => g.chemistry === checked('chemistry') && g.rule === r).values[mask]); div.append(name, value); return div;
  }));
  $('material').replaceChildren(...plan.mineral_indices.map(row => { const option = document.createElement('option'); option.value = row.mineral; option.textContent = `${row.mineral} · ${pct(row.value)}`; return option; }));
  $('material').value = plan.limiting_mineral; drawNetwork();
  if (announce) $('announcement').textContent = `${plan.countries.length} countries. ${ruleNames[rule()]}. Joint index ${pct(plan.exact_joint_index)}. ${$('error-reading').textContent}`;
}
function stageOf(node) {
  if (node.endsWith('_mine') || node === 'Trade from countries with no mining') return 0;
  if (node.endsWith('_ref_poss') || node === 'Unaccounted for Additional Refining Production') return 1;
  if (node.endsWith('_ref') || node === 'Missing Refined Material Trade' || node === 'Trade from countries with no refining') return 2;
  if (node.endsWith('_cath_poss')) return 3;
  return 4;
}
function drawNetwork() {
  const mineral = $('material').value, target = checked('chemistry'), rows = data.networks[mineral];
  const ancestors = new Set([target]); let changed = true;
  while (changed) { changed = false; for (const row of rows) if (ancestors.has(row.target) && !ancestors.has(row.source)) { ancestors.add(row.source); changed = true; } }
  const edges = rows.filter(r => ancestors.has(r.source) && ancestors.has(r.target));
  const layers = Array.from({ length: 5 }, () => []);
  for (const node of ancestors) layers[stageOf(node)].push(node);
  layers.forEach(layer => layer.sort());
  const height = Math.max(620, 130 + Math.max(...layers.map(l => l.length)) * 36), positions = new Map();
  layers.forEach((nodes, s) => nodes.forEach((node, j) => positions.set(node, { x: 15 + s * 220, y: 85 + j * (height - 150) / Math.max(1, nodes.length - 1), stage: s })));
  const svg = $('network'); svg.setAttribute('viewBox', `0 0 1120 ${height}`); svg.replaceChildren(); svg.toggleAttribute('data-playing', !!timer);
  const NS = 'http://www.w3.org/2000/svg';
  const make = (tag, attrs, text) => { const element = document.createElementNS(NS, tag); for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value); if (text !== undefined) element.textContent = text; return element; };
  svg.append(make('title', { id: 'network-title' }, `${mineral} source-flow context for ${target === 'NCM' ? 'NMC' : target}`), make('desc', { id: 'network-desc' }, 'Historical source flows that can reach this cathode. Selected focal countries are highlighted. This is flow context, not an observed disruption or optimized rerouting. A numerical table follows.'));
  const defs = make('defs', {}), pattern = make('pattern', { id: 'uncertain-hatch', width: 8, height: 8, patternUnits: 'userSpaceOnUse' }); pattern.append(make('path', { d: 'M0 8L8 0', stroke: 'var(--line)', 'stroke-width': 1 })); defs.append(pattern); svg.append(defs);
  const heads = ['MINING / RAW', 'BEFORE REFINING', 'REFINED MATERIAL', 'CATHODE INPUT', 'CATHODE']; heads.forEach((name, j) => svg.append(make('text', { x: 15 + j * 220, y: 38, class: 'stage-heading' }, name)));
  const focal = new Set(data.countries.filter((_, j) => mask >> j & 1));
  const selectedNode = node => focal.has(node.split('_')[0]);
  const max = Math.max(...edges.map(r => r.value), 1);
  for (const edge of edges) {
    if (edge.value <= 0) continue;
    const a = positions.get(edge.source), b = positions.get(edge.target), x1 = a.x + 150, x2 = b.x, y1 = a.y + 12, y2 = b.y + 12;
    const focus = selectedNode(edge.source) || selectedNode(edge.target);
    const dim = stage >= 0 && a.stage !== stage && b.stage !== stage;
    const path = make('path', { d: `M${x1} ${y1}C${(x1 + x2) / 2} ${y1},${(x1 + x2) / 2} ${y2},${x2} ${y2}`, class: `network-edge${focus ? ' selected' : ''}${dim ? ' dimmed' : ''}`, 'stroke-width': Math.max(.65, 8 * edge.value / max) }); path.append(make('title', {}, `${edge.source} → ${edge.target}: ${edge.value.toFixed(3)} tonnes`)); svg.append(path);
  }
  for (const [node, position] of positions) {
    const isSelected = selectedNode(node), label = node.split('_')[0]; const j = data.countries.indexOf(label); let short = j >= 0 ? names[j] : label;
    if (unknown.has(node)) short = node === 'Unknown Raw Material Source_mine' ? 'Unknown raw source' : node === 'Missing Refined Material Trade' ? 'Missing refined trade' : node === 'Unaccounted for Additional Refining Production' ? 'Additional refining' : node === 'Trade from countries with no mining' ? 'Indirect raw trade' : 'Indirect refined trade';
    const group = make('g', {}); group.append(make('rect', { x: position.x, y: position.y, width: 150, height: 25, class: `node${isSelected ? ' selected' : ''}${unknown.has(node) ? ' uncertain' : ''}` }), make('text', { x: position.x + 7, y: position.y + 17, class: `node-label${isSelected ? ' selected' : ''}` }, short.length > 23 ? short.slice(0, 21) + '…' : short), make('title', {}, node)); svg.append(group);
  }
  $('network-caption').textContent = `${mineral}: ${edges.length} source records (${edges.filter(r => r.value > 0).length} positive links drawn) that can reach ${target === 'NCM' ? 'NMC' : target}. Width follows contained-material flow with a 0.65px visibility floor; node heights are uniform for readability. Hatched nodes represent uncertainty. No lithium tonnes are added to other minerals.`;
  $('flow-table').replaceChildren(...edges.map(edge => { const tr = document.createElement('tr'); for (const value of [edge.source, edge.target, edge.value.toFixed(4)]) { const td = document.createElement('td'); td.textContent = value; tr.append(td); } return tr; }));
  $('stage-label').textContent = stage < 0 ? 'All stages' : heads[stage]; $('previous').disabled = stage < 0; $('next').disabled = stage === 4;
}
$('open').addEventListener('click', () => { opened = true; $('open').setAttribute('aria-expanded', 'true'); if (data) { $('workspace').hidden = false; $('load-state').hidden = true; } $('desk').scrollIntoView(); $('desk').focus({ preventScroll: true }); });
document.querySelector('.skip').addEventListener('click', event => { event.preventDefault(); $('open').click(); });
for (const input of document.querySelectorAll('.controls input')) input.addEventListener('change', () => { stop(); stage = -1; $('sensitivity').checked = false; render(true); });
$('sensitivity').addEventListener('change', () => { stop(); stage = -1; render(true); });
$('example').addEventListener('click', () => { document.querySelector('input[name="chemistry"][value="NCM"]').checked = true; document.querySelector('input[name="rule"][value="proportional"]').checked = true; $('sensitivity').checked = false; groupChanged(56); });
$('paper-group').addEventListener('click', () => groupChanged(15)); $('all').addEventListener('click', () => groupChanged(255)); $('none').addEventListener('click', () => groupChanged(0));
$('material').addEventListener('change', () => { stop(); stage = -1; drawNetwork(); });
$('next').addEventListener('click', () => { stop(); stage = Math.min(4, stage + 1); drawNetwork(); });
$('previous').addEventListener('click', () => { stop(); stage = Math.max(-1, stage - 1); drawNetwork(); });
$('trace').addEventListener('click', () => {
  if (timer) return stop();
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { stage = Math.min(4, stage + 1); drawNetwork(); return; }
  stage = 0; drawNetwork(); $('trace').textContent = 'Pause trace';
  timer = setInterval(() => { stage++; drawNetwork(); if (stage >= 4) stop(); }, 800);
});
$('network-details').addEventListener('toggle', () => { if (!$('network-details').open) stop(); });
document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
new IntersectionObserver(entries => { if (!entries[0].isIntersecting) stop(); }).observe($('network-details'));
$('theme').addEventListener('click', () => { const dark = document.documentElement.toggleAttribute('data-dark'); $('theme').setAttribute('aria-pressed', String(dark)); $('theme').textContent = dark ? 'Light' : 'Dark'; });
$('text-size').addEventListener('click', () => { textScale = (textScale + 1) % 3; const scale = [100, 125, 200][textScale]; document.documentElement.style.fontSize = `${scale}%`; document.documentElement.toggleAttribute('data-large-text', scale === 200); $('text-size').textContent = `Body text: ${scale}%`; });
try { $('notes').value = localStorage.getItem('crossed-paths-notes') || ''; } catch { $('note-status').textContent = 'Storage unavailable; export can still include your note.'; }
$('save-notes').addEventListener('click', () => { try { localStorage.setItem('crossed-paths-notes', $('notes').value); $('note-status').textContent = 'Saved in this browser.'; } catch { $('note-status').textContent = 'Could not save. Export the review instead.'; } });
$('clear-notes').addEventListener('click', () => { undo = $('notes').value; $('notes').value = ''; $('undo-notes').disabled = false; try { localStorage.removeItem('crossed-paths-notes'); } catch {} $('note-status').textContent = 'Cleared. Undo is available until reload.'; });
$('undo-notes').addEventListener('click', () => { $('notes').value = undo; $('undo-notes').disabled = true; $('note-status').textContent = 'Restored in the editor. Save to keep it.'; });
$('inspect').addEventListener('click', () => { stop(); const plan = current(); $('certificate-label').textContent = plan.rule === 'proportional' ? 'Proportional routing has no capacity cut certificate. The exported index follows the source’s routing definition.' : plan.rule === 'minimum' ? 'The LP certificate maximizes non-focal flow. Minimum vulnerability is one minus that normalized flow.' : 'The LP certificate matches a feasible flow to a cut capacity in the specified model. It does not certify physical supplier safety.'; $('evidence-body').textContent = JSON.stringify(plan, null, 2); $('evidence').showModal(); });
$('close-evidence').addEventListener('click', () => $('evidence').close());
$('export').addEventListener('click', () => { const plan = current(); const a = document.createElement('a'), url = URL.createObjectURL(new Blob([JSON.stringify(plan, null, 2) + '\n'], { type: 'application/json' })); a.href = url; a.download = `crossed-paths-${plan.source_chemistry}-${plan.rule}-${mask}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); });
async function load() {
  $('retry').hidden = true; $('load-state').hidden = false; $('load-state').textContent = 'Loading the complete country-group study…';
  try {
    const indexResponse = await fetch('index.json'); if (!indexResponse.ok) throw new Error(`Index HTTP ${indexResponse.status}`); const index = await indexResponse.json(); const response = await fetch('study.json.gz'); if (!response.ok) throw new Error(`Study HTTP ${response.status}`); const bytes = await response.arrayBuffer(); const hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(v => v.toString(16).padStart(2, '0')).join(''); if (hash !== index.compressed_sha256) throw new Error('Study bytes do not match the published hash.');
    data = JSON.parse(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text()); if (data.games.length !== 10 || data.games.some(g => g.values.length !== 256)) throw new Error('Incomplete country-group table.'); render(); $('load-state').textContent = 'All country-group results loaded. Open the review desk to explore.'; if (opened) { $('workspace').hidden = false; $('load-state').hidden = true; }
  } catch (error) { data = null; $('workspace').hidden = true; $('load-state').textContent = `Study data could not load. ${error.message} The research and source links remain below.`; $('retry').hidden = false; }
}
$('retry').addEventListener('click', load); load();
