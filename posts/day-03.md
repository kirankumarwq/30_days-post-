---
title: "Default Gateway vs. DNS Server: Why One Fails Differently"
published: true
description: "Stop guessing when users say 'the internet is down.' Learn the exact symptom difference between a broken default gateway and a broken DNS server."
tags: networking, itsupport, sysadmin, troubleshooting
series: "30 Days of Practical Networking"
publish_date: "2026-12-22"
cover_image: "https://raw.githubusercontent.com/kirankumarwq/30_days-post-/main/images/day-03.png"
---

When someone at **Branch A** sends a ticket saying *"the internet is down,"* beginners often reboot the router, flush DNS, and reset the network adapter in random order.

In reality, two settings on every network card cause most of those tickets—and **they break in completely different ways**:
- **Default Gateway = The Exit Door** (routes packets off your local subnet to other networks and the internet)
- **DNS Server = The Phonebook** (translates human-friendly domain names like `example.com` into IP addresses like `203.0.113.10`)

If you mix them up, you waste time fixing the wrong thing.

## What Happens When the Default Gateway Is Broken
Imagine a workstation at **Branch A** with:
- IP Address: `10.0.10.25/24`
- Default Gateway: `10.0.10.99` *(wrong! The real router is `10.0.10.1`)*
- DNS Server: `10.0.10.1`

What works and what fails:
- **Local LAN works:** You can still reach the office printer at `10.0.10.50` because traffic stays inside `10.0.10.0/24`—it never needs the exit door.
- **External IPs fail:** `ping 203.0.113.10` times out or returns *Destination host unreachable* because the PC doesn't know which router leads outside.
- **Websites fail:** Everything outside the LAN is unreachable—even by raw IP address.

## What Happens When DNS Is Broken
Now keep the gateway right (`10.0.10.1`), and break only the DNS server (say it points to a dead server at `10.0.10.200`):
- **Local LAN works:** `10.0.10.50` still responds fine.
- **External IPs work:** `ping 203.0.113.10` succeeds cleanly!
- **Websites fail:** Opening `https://example.com` immediately throws *DNS_PROBE_FINISHED_NXDOMAIN* or *Server IP address could not be found*—because the PC knows how to leave the building, just not what IP address `example.com` lives at.

## Side-by-Side Diagnosis Table

| Test | Gateway Broken | DNS Broken | Both Working |
|---|---|---|---|
| `ping 10.0.10.50` (Local LAN device) | Works | Works | Works |
| `ping 203.0.113.10` (External IP) | **Fails** | Works | Works |
| `Resolve-DnsName example.com` (Name lookup) | **Fails** *(if DNS is outside LAN)* | **Fails** | Works |
| Open `https://example.com` | **Fails** | **Fails** | Works |

## The 10-Second PowerShell Triage
The next time you get a *"no internet"* call, run these three commands in order before touching any router:

```powershell
# 1. Confirm your Gateway and DNS settings
Get-NetIPConfiguration | Select-Object InterfaceAlias, IPv4DefaultGateway, DNSServer

# 2. Test the Exit Door (can you reach an external IP without DNS?)
Test-Connection 203.0.113.10 -Count 2

# 3. Test the Phonebook (can you resolve a domain name?)
Resolve-DnsName example.com
```

*(Swap `203.0.113.10` for any reachable public IP when testing on a live network.)*

If Step 2 succeeds and Step 3 fails, **stop troubleshooting the ISP line**—your exit door is wide open, and you have a pure DNS issue. If Step 2 fails right away, check the default gateway address, local router, or uplink cable first.
