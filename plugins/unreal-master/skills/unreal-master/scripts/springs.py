"""Springs for a Chaos vehicle from its weight and the rhythm you want.
  springs.py MASS_KG WHEELBASE_CM COM_FROM_MIDDLE_CM(+ is forward) SWINGS_PER_SECOND
Two axles, two wheels each, the default eight solver steps, Unreal 5.9.0. A start, not a verdict: confirm with a drop."""
import sys
def springs(mass, base, com, f):
    front = mass * (.5 + com / base); drop = 24.8 / f ** 2
    return {"Suspension Max Drop (all)": round(drop, 1), "Spring Rate front": round(.198 * front / 2 * f * f), "Spring Rate rear": round(.198 * (mass - front) / 2 * f * f)}
if __name__ == "__main__":
    if len(sys.argv) != 5: raise SystemExit(__doc__)
    for k, v in springs(*map(float, sys.argv[1:])).items(): print(k, v)
