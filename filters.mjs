export function matches(item, filters) {
  return (!filters.state || item.states.includes(filters.state)) &&
    (!filters.plan || item.plans.includes(filters.plan)) &&
    (!filters.money || item.cases.includes(filters.money));
}
