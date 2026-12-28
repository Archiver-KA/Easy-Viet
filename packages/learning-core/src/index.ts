// Integer tenths throughout. On transport replay the caller returns the old
// receipt without invoking this transition.
export function advance(
  state: { cursor: number; mistakes: number; units: number; revision: number },
  maxPoints: number,
  correct: boolean | null,
) {
  if ((maxPoints !== 0 && maxPoints !== 10) || (correct === null && maxPoints !== 0)) {
    throw new RangeError('Unsupported scoring unit')
  }
  const revision = state.revision + 1
  if (correct === false) {
    return { revision, cursor: state.cursor, mistakes: state.mistakes + 1, units: state.units }
  }
  return {
    revision,
    cursor: state.cursor + 1,
    mistakes: 0,
    units: state.units + Math.max(0, maxPoints - state.mistakes),
  }
}
