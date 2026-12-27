# 38. Platform adapter contract
Status: approved decisions; documentation consistency reviewed; implementation gates open.
D1–D5: Creem web; Apple/Google billing subject to applicable policy; RevenueCat candidate only; Better Auth backend with platform OAuth adapter; native bridge only where required; parallel iOS/Android roadmap with separate release gates.
J2/J3: system browser OAuth with PKCE and validated callback; backend verifies session. Web secure HttpOnly cookie; mobile native secure storage per auth contract. Never trust callback or client purchase status. Exact token exchange, refresh, revocation, redirect allowlist and SDK compatibility remain implementation gates.
J4/J5: cache assets only; no offline learning mutation or unlock. Cache identity asset ID + version + hash + variant; private assets user scoped. Document 25 owns integrity and disposal. H5: suspend render loop on background; retain learning context; revalidate session when needed. Platform adapters cannot grant entitlement or mutate learning state.

## Payment authority
Document 02 owns persistence requirements; document 10 owns effective subscription selection, verified provider events, quota and reconciliation invariants. Platform adapters do not grant entitlements. Physical migration and cycle semantics remain implementation gates.
