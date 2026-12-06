export async function loadSnapshot() {
  const response = await fetch('data/scenarios.json', {cache: 'no-store'});
  if (!response.ok) throw new Error('Could not load scenarios');
  return response.json();
}

export function matches(item, filters) {
  return (!filters.state || item.states.includes(filters.state)) &&
    (!filters.plan || item.plans.includes(filters.plan)) &&
    (!filters.money || item.cases.includes(filters.money));
}
