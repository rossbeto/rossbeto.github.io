# Portfolio card: vpn-prototype

<!-- Local card (data/projects.yml, mode: local). -->

## Title
vpn-prototype: multi-tenant VPN control plane and gateways

## Pitch
A working prototype of a multi-tenant VPN service: a control plane owns tenants, users, devices and leases, and WireGuard gateways pull their desired state from it.
- A personal study of how a VPN service works end to end; the aim is to generalise the idea and improve it later.
- Control plane in plain Python (standard library) on SQLite, with a JSON HTTP API for operators, tenant admins, apps and gateway agents.
- Gateway agents enrol with single-use tokens, long-poll for config and apply it with `wg syncconf`.
- Per-tenant DNS policy on shared gateways, with Unbound, AdGuard Home or AdGuard in front of Unbound per gateway.
- Lab-tested on 2026-12-06: 134 of 134 end-to-end checks and 21 unit tests. Not production-ready; the gaps are listed in the design doc.

## Media
- `tests/e2e.sh`: builds the lab, runs 2 passes of 67 checks with different DNS backends, removes everything (about 8 minutes).
- `./pv lab up unbound adguard`: gateway 1 (eu) on Unbound, gateway 2 (us) on AdGuard Home.
- `./pv lab demo`: two tenants, users, and two clients connected to the eu gateway.
- `./pv lab shell client-a`: `drill wikipedia.org` is blocked for one tenant and not for the other, on the same gateway.

## Highlights
**How it works**
- The app registers a device public key and asks to connect; the control plane picks the least-loaded gateway in the region.
- The connect reply waits until the gateway has installed the peer (`applied: true`), so the client can handshake at once.
- Neither the gateway's nor the device's private key ever reaches the control plane.
- Auth: an operator token, tenant API keys stored as SHA-256, short-lived user JWTs; tests cover `alg=none`, tampering and expiry.
- Quotas per user and per tenant, with explicit error codes such as `device_limit`.

**Per-tenant DNS on a shared gateway**

| Backend | Tenant blocklist |
|---|---|
| `unbound` | Unbound tags: `access-control-tag` per tunnel IP, `local-zone-tag` per domain |
| `adguard` | one AdGuard client per tenant, rules with `$client=` |
| `adguard+unbound` | policy in AdGuard, since Unbound sees every query from 127.0.0.1 and can't tell tenants apart |

**Measured in the lab**
- Revocation, from API call to peer gone on the gateway: about 0.36-0.46 s.
- Tenant policy change to the client seeing the block: about 0.36 s with Unbound, 1.3-1.7 s with AdGuard.
- Control plane stopped: connected clients keep working; agents resync within one poll when it returns.
- Moving region gives a new gateway and IP; idle leases are reaped.

**Lessons**
- Gateways that pull desired state and acknowledge it keep the control plane simple and survive its outages.
- Per-tenant DNS needs the resolver to see the client's address; a chained resolver loses it, so policy must sit at the front.
- Write the gaps down: plain HTTP, an HS256 shared secret, SQLite on one node and no TCP fallback are all still open.

## Tech stack
Python (standard library) · SQLite · WireGuard · nftables · Unbound · AdGuard Home · Docker Compose · Bash · unittest

## Links
- Repository: private for now; a walkthrough is available on request.
