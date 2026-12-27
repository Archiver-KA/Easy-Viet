# 39. Build and release
Status: approved decisions; documentation consistency reviewed; implementation gates open.
E1/E3/K2: pnpm workspace, exact dependency versions and committed lockfile; compatibility matrix before implementation; GitHub Actions with native build runners. Web build Next.js; mobile Vite bundle embedded by Capacitor; native iOS and Android signing and release gates independently verified. No server secrets in client bundles.
GATE-01: verify Node/pnpm/Next/React/Vite/Capacitor, Xcode/iOS and Android toolchain compatibility before locking versions.
GATE-03: RevenueCat candidate evaluation: SDK compatibility, cost, verified webhooks and account mapping.
GATE-04: verify applicable Apple/Google policies by market, billing, privacy, account deletion, signing and store submission requirements before release. No compliance claim is made.
