import fs from 'node:fs';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import { review } from '../website/engine.mjs';
const data=JSON.parse(zlib.gunzipSync(fs.readFileSync(new URL('../website/study.json.gz',import.meta.url))));
const oracle=JSON.parse(fs.readFileSync(new URL('../results/conditional-attribution-oracle.json',import.meta.url)));
let checks=0;
for(const game of data.games){
 const expected=oracle.find(x=>x.chemistry===game.chemistry&&x.rule===game.rule);
 for(let mask=0;mask<256;mask++){
  const r=review(data,game.chemistry,game.rule,mask,'  review note  ');
  assert.equal(r.exact_joint_index,game.values[mask]);assert.equal(r.clipped_sum_shortcut,game.shortcuts[mask].clipped_sum);assert.equal(r.largest_singleton_shortcut,game.shortcuts[mask].largest_singleton);assert.equal(r.manual_note,'review note');assert.equal(r.countries.length,mask.toString(2).replaceAll('0','').length);
  assert.ok(r.shapley_allocation_for_chosen_group.every((x,j)=>Math.abs(x.value-expected.conditional_permutation_oracle[mask][j])<1e-9));assert.ok(Math.abs(r.shapley_allocation_for_chosen_group.reduce((a,b)=>a+b.value,0)-(r.exact_joint_index-game.values[0]))<1e-9);
  const max=Math.max(...r.mineral_indices.map(x=>x.value));assert.equal(r.exact_joint_index,max);
  if(game.rule!=='proportional'){assert.ok(r.capacity_certificate);assert.ok(Math.abs(r.capacity_certificate.cut.reduce((sum,e)=>sum+e.capacity,0)/r.capacity_certificate_normalization_total_tonnes-r.capacity_certificate.value)<1e-7);const transformed=game.rule==='minimum'?1-r.capacity_certificate.value:r.capacity_certificate.value;assert.ok(Math.abs(transformed-r.mineral_indices.find(x=>x.mineral===r.limiting_mineral).value)<1e-7);}
  checks++;
 }
}
for(const mask of [-1,256,1.5,'2',NaN])assert.throws(()=>review(data,'NCM','proportional',mask));
assert.throws(()=>review(data,'BAD','proportional',0));assert.throws(()=>review(data,'LFP','BAD',0));
console.log('All',checks,'reviews, conditional allocations, limiting minerals, certificates and exports match independent evidence.');
