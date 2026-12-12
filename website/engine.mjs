export const RULES = ['proportional', 'minimum', 'known_maximum', 'extreme_maximum', 'stage_cap_sensitivity'];
const choose = (n, k) => { let r = 1; for (let j = 1; j <= k; j++) r = r * (n - j + 1) / j; return r; };
export function allocation(values, mask) {
  const members = Array.from({ length: 8 }, (_, j) => j).filter(j => mask >> j & 1);
  const n = members.length, result = Array(8).fill(0);
  if (!n) return result;
  for (const j of members) {
    const rest = mask ^ (1 << j);
    for (let subset = rest; ; subset = (subset - 1) & rest) {
      const k = subset.toString(2).replaceAll('0', '').length;
      result[j] += (values[subset | (1 << j)] - values[subset]) / (n * choose(n - 1, k));
      if (!subset) break;
    }
  }
  return result;
}
export function review(data, chemistry, rule, mask, note = '') {
  if (!['LFP', 'NCM'].includes(chemistry) || !RULES.includes(rule) || !Number.isInteger(mask) || mask < 0 || mask > 255) throw new Error('Choose a supported chemistry, assumption and country group.');
  const game = data.games.find(g => g.chemistry === chemistry && g.rule === rule);
  const minerals = chemistry === 'LFP' ? ['Lithium'] : ['Lithium', 'Cobalt', 'Nickel', 'Manganese'];
  const pairValues = minerals.map(mineral => ({ mineral, value: data.pairs[`${chemistry}|${mineral}|${rule}`][mask] }));
  const limiting = pairValues.reduce((a, b) => b.value > a.value ? b : a);
  const shares = allocation(game.values, mask);
  return {
    chemistry: chemistry === 'NCM' ? 'NMC (source alias NCM)' : chemistry,
    source_chemistry: chemistry, rule, country_mask: mask,
    countries: data.countries.filter((_, j) => mask >> j & 1),
    exact_joint_index: game.values[mask],
    largest_singleton_shortcut: game.shortcuts[mask].largest_singleton,
    clipped_sum_shortcut: game.shortcuts[mask].clipped_sum,
    clipped_sum_minus_exact: game.shortcuts[mask].clipped_minus_exact,
    limiting_mineral: limiting.mineral, mineral_indices: pairValues,
    shapley_allocation_for_chosen_group: data.countries.map((country, j) => ({ country, value: shares[j], selected: !!(mask >> j & 1) })),
    source_commit: data.source_commit, first_cells_sha256: data.first_cells_sha256,
    capacity_certificate_units: 'Cut-edge capacities are metric tonnes of the contained element; certificate value is normalized flow.',
    capacity_certificate_normalization_total_tonnes: data.networks[limiting.mineral].filter(r => r.target === chemistry).reduce((sum, r) => sum + r.value, 0),
    capacity_certificate: data.certificates[`${chemistry}|${limiting.mineral}|${mask}|${rule}`] || null,
    stage_cap_sensitivity_is_authored: rule === 'stage_cap_sensitivity',
    scope: 'Fixed 2020 material-flow model. An exposure index, not a disruption probability, causal attribution, current supply forecast or validated physical correction. Assumption cases are not confidence intervals.',
    manual_note: note.trim() || null,
  };
}
