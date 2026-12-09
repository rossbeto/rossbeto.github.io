# Portfolio card: vpn-homelab

<!-- Local card (data/projects.yml, mode: local). -->

## Title
vpn-homelab: WireGuard server with switchable DNS filtering

## Pitch
A personal WireGuard VPN server for a VPS or a home machine, with a DNS filter you can switch between Unbound, AdGuard Home, or AdGuard in front of Unbound.
- A personal study of how a VPN service works end to end; the aim is to generalise the idea and improve it later.
- One CLI, `./hl`: start and stop, add and remove peers, show a QR code, switch the DNS backend live, verify.
- WireGuard and nftables run inside the container's network namespace; the host's firewall, routes and DNS stay untouched.
- A local Docker lab simulates a client, a home LAN, a private network and "the Internet", with no host ports.
- Lab-tested on 2026-12-06: 80 end-to-end checks over the three DNS modes. Not yet run on a real VPS.

## Media
- `tests/run.sh`: builds the lab, runs the checks for each DNS mode, writes `tests/results/`, removes everything.
- `./hl lab up adguard && ./hl lab add phone && ./hl lab connect phone`: a lab client on the tunnel.
- `./hl dns unbound`: switch the DNS backend on a running system.
- `./hl add phone && ./hl qr phone`: a peer config to scan with the WireGuard app.

## Highlights
**Test results (lab, 2026-12-06)**

| DNS backend | Checks |
|---|---|
| unbound | 24 / 24 |
| adguard | 27 / 27 |
| adguard+unbound | 29 / 29 |

**What the tests cover**
- Tunnel: handshake, IPv4 and IPv6 ping, default route through the tunnel.
- Firewall: NAT egress, the allowed home LAN reachable, other private ranges and SMTP blocked, client-to-client rule.
- DNS: blocked names and subdomains, `FORCE_DNS` catching queries sent to 1.1.1.1, DNSSEC `ad` flag, a bogus DNSSEC record never delivered.
- Revocation: a removed peer loses the tunnel and the Internet at once.

**Design choices**
- Explicit server setup (`ip link`, `wg syncconf`, one nftables table replaced atomically) instead of `wg-quick`, so each step is visible.
- Peers are files in `state/peers/<name>/`; a client may bring its own public key, so its private key never touches the server.
- One blocklist file, rendered to RPZ for Unbound and to adblock rules for AdGuard, for a fair comparison.
- AdGuard is configured through its REST API, not a pre-baked YAML.
- The AdGuard admin UI is reachable only from inside the tunnel.

**Unbound vs AdGuard, measured**
- Blocked names: Unbound answers NXDOMAIN, AdGuard answers 0.0.0.0.
- Cold first lookup: about 290-450 ms for recursive Unbound, about 33 ms for AdGuard forwarding to Quad9 over DoH.
- In the chained mode, blocked names never reach Unbound.

**Lessons**
- The tests found real bugs: an outdated DNSSEC root anchor broke all resolution, now fetched at start.
- `drill -Q` exits 0 on SERVFAIL, so a test passed while DNS was broken; checks now read the rcode and answer.
- Containers sharing one network namespace keep a VPN lab safe to run on a dev machine.

## Tech stack
WireGuard · nftables · Docker Compose · Bash · Unbound (RPZ, DNSSEC) · AdGuard Home · Alpine Linux

## Links
- Repository: private for now; a walkthrough is available on request.
