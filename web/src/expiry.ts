export type Item = {
  id: number;
  name: string;
  quantity: number;
  expires: string | null;
};

const DAY_MS = 86_400_000;

/** Whole days from today until the ISO date `expires`; negative once it has passed. */
export function daysLeft(expires: string, today: Date): number {
  const start = Date.UTC(today.getFullYear(), today.getMonth(), today.getDate());
  return Math.round((Date.parse(`${expires}T00:00:00Z`) - start) / DAY_MS);
}

function plural(n: number, word: string): string {
  return `${n} ${word}${n === 1 ? "" : "s"}`;
}

export function label(item: Item, today: Date): string {
  if (!item.expires) return "keeps";
  const days = daysLeft(item.expires, today);
  if (days < 0) return `expired ${plural(-days, "day")} ago`;
  if (days === 0) return "expires today";
  return `${plural(days, "day")} left`;
}

/** Items that expire within `withinDays` days (expired ones included), soonest first. */
export function useSoon(list: Item[], today: Date, withinDays = 3): Item[] {
  return list
    .filter((item) => item.expires && daysLeft(item.expires, today) <= withinDays)
    .sort((a, b) => a.expires!.localeCompare(b.expires!));
}
