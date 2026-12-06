import { matches } from './filters.mjs';

const sheet = 'https://docs.google.com/spreadsheets/d/1DFR-SdeXqfrSFTfNq3TVDTGNH6Py00Wi9gxd5bZYHIc/edit';
const figma = 'https://www.figma.com/design/jfYmg0alWCawg2ozovfQrb/?node-id=';
const steps = [
  {label:'01 / ENTRY', title:'Start from Account', text:'Open the policy in Account and choose “Update policy.” HostedX opens Policy details with the current policy information.', note:'Use a fresh synthetic policy with the correct treatment. If Update policy is missing, stop and ask for an eligible test policy.', node:'5793-9049'},
  {label:'02 / STATE CHANGE', title:'Tell us about the move', text:'Save a supported out-of-state mailing address. On the move explainer, the design says “Moving to {Virginia}?” and “Let’s get you covered.”', note:'The new state is named throughout. “Nevermind, I’m not moving” is the safe way back.', node:'5793-10117', images:['explainer']},
  {label:'03 / QUOTE', title:'Build the new policy', text:'Answer the destination-specific questions, then review coverage. Drivers and vehicles carry over; required information for the new state is requested before pricing.', note:'Look for coverage changes and the quoted price. Required questions depend on the destination and policy.', node:'5793-9185'},
  {label:'04 / REVIEW', title:'Review before agreeing', text:'Review the replacement policy, its coverages and price before the legal agreements. The effective date should be visible before confirmation.', note:'This review applies to charge, zero and refund outcomes.', node:'5793-9372'},
  {label:'05 / PAYMENT SCHEDULE', title:'See the new schedule', text:'For monthly billing, a schedule appears before Legal only when at least one future bill exists and every future bill has a date. Full-term billing has no monthly schedule.', note:'The design is illustrative: the sheet notes that its schedule heading conflicts with a later decision. Missing dates are not a schedule pass.', node:'5793-10142', images:['schedule']},
  {label:'06 / PAYMENT', title:'Payment only when due', text:'After review and applicable schedule, Legal precedes checkout for an amount due. Zero and refund outcomes skip checkout.', note:'Current Jam hold: stop before authorizing, paying or binding. The design is an example, not permission to pay.', node:'5793-9437', images:['checkout']},
  {label:'07 / CONFIRMATION', title:'A new state, a new policy', text:'The designs say “You are now covered in {Virginia}!” A refund confirmation also describes the refund. Only a verified bound result supports a success or refund claim.', note:'The paid design names a card as an example; the sheet says name only the selected card when known, otherwise omit the sentence. Confirmation testing is deferred during the hold.', node:'5793-9521', images:['paid','refund']}
];
const panel = document.querySelector('#journey-panel');
function showStep(index) {
  const s = steps[index];
  document.querySelectorAll('[data-step]').forEach((button, i) => button.setAttribute('aria-selected', String(i === index)));
  panel.replaceChildren();
  const copy = document.createElement('div'); copy.className = 'journey-copy';
  const tag = document.createElement('p'); tag.className = 'eyebrow'; tag.textContent = s.label;
  const heading = document.createElement('h3'); heading.textContent = s.title;
  const text = document.createElement('p'); text.textContent = s.text;
  const note = document.createElement('p'); note.className = 'callout'; note.textContent = s.note;
  const link = document.createElement('a'); link.href = figma + s.node; link.textContent = 'View this design in Figma ↗';
  copy.append(tag, heading, text, note, link);
  const visual = document.createElement('div'); visual.className = 'journey-visual';
  if (s.images) {
    s.images.forEach((name) => { const img = document.createElement('img'); img.src = `images/${name}.png`; img.alt = name === 'paid' ? 'Paid confirmation design example' : name === 'refund' ? 'Refund confirmation design example' : `${s.title} design example`; visual.append(img); });
  } else {
    const tile = document.createElement('div'); tile.className = 'design-link';
    const number = document.createElement('span'); number.textContent = s.label;
    const title = document.createElement('strong'); title.textContent = s.title;
    const caption = document.createElement('p'); caption.textContent = 'Open the linked final design to see the complete screen.';
    tile.append(number, title, caption); visual.append(tile);
  }
  panel.append(copy, visual);
}
document.querySelectorAll('[data-step]').forEach((button, index) => button.addEventListener('click', () => showStep(index)));
showStep(0);

const state = document.querySelector('#state'), plan = document.querySelector('#plan'), money = document.querySelector('#money-filter');
const results = document.querySelector('#results'), count = document.querySelector('#count'), more = document.querySelector('#more');
let all = [], visible = 8;
function render() {
  const filtered = all.filter(item => matches(item, {state:state.value, plan:plan.value, money:money.value}));
  count.textContent = `${filtered.length} scenario${filtered.length === 1 ? '' : 's'} found`;
  results.replaceChildren();
  for (const item of filtered.slice(0, visible)) {
    const card = document.createElement('article'); card.className = 'scenario';
    const top = document.createElement('div'); top.className = 'scenario-top';
    const id = document.createElement('span'); id.className = 'scenario-id'; id.textContent = item.id;
    const status = document.createElement('span'); status.className = 'status ' + item.status.toLowerCase(); status.textContent = `PT: ${item.status || 'Not set'}`;
    top.append(id, status);
    const title = document.createElement('h3'); title.textContent = item.title;
    const expected = document.createElement('p'); expected.textContent = item.expected;
    const meta = document.createElement('p'); meta.className = 'scenario-meta'; meta.textContent = [...item.states, ...item.plans, ...item.cases].join(' · ') || 'See sheet for setup';
    const links = document.createElement('div'); links.className = 'scenario-links';
    const account = document.createElement('a'); account.href = sheet + '#gid=1234567821'; account.textContent = 'Test account: see sheet ↗';
    const row = document.createElement('a'); row.href = sheet + `#gid=1006&range=A${item.row}`; row.textContent = 'Open scenario ↗';
    links.append(account, row); card.append(top, title, expected, meta, links); results.append(card);
  }
  if (!filtered.length) { const empty = document.createElement('p'); empty.className = 'empty'; empty.textContent = 'No matching scenarios. Clear a filter or check the live sheet for cases with an unspecified state or plan.'; results.append(empty); }
  more.hidden = filtered.length <= visible;
}
for (const control of [state, plan, money]) control.addEventListener('change', () => { visible = 8; render(); });
document.querySelector('#clear').addEventListener('click', () => { state.value = ''; plan.value = ''; money.value = ''; visible = 8; render(); });
more.addEventListener('click', () => { visible += 8; render(); });
try {
  const response = await fetch('data/scenarios.json');
  if (!response.ok) throw new Error('Could not load scenarios');
  const data = await response.json(); all = data.scenarios;
  const states = [...new Set(all.flatMap(item => item.states))].sort();
  states.forEach(code => { const option = document.createElement('option'); option.value = code; option.textContent = code; state.append(option); });
  document.querySelector('#data-time').textContent = 'Data as of ' + new Intl.DateTimeFormat('en-US', {timeZone:'America/Chicago', dateStyle:'medium', timeStyle:'short'}).format(new Date(data.asOf)) + ' CT';
  render();
} catch {
  count.textContent = 'Scenario snapshot unavailable';
  results.textContent = 'Open the test sheet to see current scenarios.';
}
