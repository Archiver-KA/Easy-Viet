# 39. Build and release
Release gates remain open. The native runner plan below is deferred. Run checks manually while CI remains off. Record environment-specific evidence in [product readiness](../product-readiness.md).
E1/E3/K2: pnpm workspace, exact dependency versions and committed lockfile; compatibility matrix before implementation; GitHub Actions with native build runners. Web build Next.js; mobile Vite bundle embedded by Capacitor; native iOS and Android signing and release gates independently verified. No server secrets in client bundles.
GATE-01: verify Node/pnpm/Next/React/Vite/Capacitor, Xcode/iOS and Android toolchain compatibility before locking versions.
GATE-03: RevenueCat candidate evaluation: SDK compatibility, cost, verified webhooks and account mapping.
GATE-04: verify applicable Apple/Google policies by market, billing, privacy, account deletion, signing and store submission requirements before release. No compliance claim is made.

## GATE-01 web/server scope · 2026-12-29

The B0–B2 web/server scope was approved independently. Mobile still requires
the Vite, Capacitor, Android and Apple compatibility checks before mobile pins.

| Component | Pin | Compatibility basis before lock |
|---|---|---|
| Node / pnpm | 24.22.3 / 11.25.0 | Existing repository pair |
| Next / React / React DOM | 16.5.3 / 19.3.1 / 19.3.1 | Next requires Node >=20.9 and accepts React 19. React DOM requires ^19.3.1 |
| TypeScript | 5.9.2 | Prisma accepts >=5.1 |
| Prisma CLI and client | 6.19.3 | Node >=18.18, same CLI as the initial migration |
| Better Auth | 1.7.32 | Accepts Next 16, React 19 and Prisma 6 |

Check the resolved peers, build and database integration before accepting this
combination. This decision covers neither app store release nor cloud deployment.

B3 local web approval · 2026-12-29. Pin ts-fsrs 6.0.1 in learning-core.
Its Node >=24 requirement matches the pinned 24.22.3 runtime. B4 only
exercises a local Creem event simulator, with no live API client.
