// Keep the chosen subscription while valid. Stable ASCII IDs break benefit ties.
type Contract = {
  id: string
  provider: string
  externalId: string | null
  state: string
  plan: string
  startsAt: Date | null
  endsAt: Date | null
}
type Cycle = { selectedId: string | null; cycleStart: Date; cycleEnd: Date; used: number }

export function effective<T extends Contract>(all: T[], current: Cycle | null, now: Date) {
  const active = all.filter(
    (c) =>
      c.state === 'ACTIVE' &&
      c.externalId &&
      (c.plan === 'SIX' || c.plan === 'UNLIMITED') &&
      c.startsAt &&
      c.endsAt &&
      c.startsAt <= now &&
      now < c.endsAt,
  )
  const compare = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0)
  const selected =
    active.find((c) => c.id === current?.selectedId) ??
    active.sort(
      (a, b) =>
        Number(b.plan === 'UNLIMITED') - Number(a.plan === 'UNLIMITED') ||
        compare(a.provider, b.provider) ||
        compare(a.externalId!, b.externalId!),
    )[0]
  if (!selected) return { selected: null, cycle: current && { ...current, selectedId: null } }
  // Every ACTIVE period came from a verified payment. Never reset on an
  // overlapping switch, even if the chosen plan has a later end.
  const cycle: Cycle =
    !current || selected.startsAt! >= current.cycleEnd
      ? { selectedId: selected.id, cycleStart: selected.startsAt!, cycleEnd: selected.endsAt!, used: 0 }
      : {
          selectedId: selected.id,
          cycleStart: current.cycleStart,
          cycleEnd: current.cycleEnd,
          used: current.used,
        }
  return { selected, cycle }
}
