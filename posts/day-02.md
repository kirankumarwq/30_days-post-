---
title: "Subnetting Without the Headache: A Practical /24 to /30 Guide"
published: true
description: "Skip binary math—here is how /24, /25, /26, /28, and /30 subnets actually show up in real office networks."
tags: networking, itsupport, sysadmin, tutorial
series: "30 Days of Practical Networking"
publish_date: "2026-12-21"
cover_image: "https://raw.githubusercontent.com/kirankumarwq/30_days-post-/main/images/day-02.png"
---

Most people hate subnetting because tutorials start with rows of `11111111.11111111`. In real-world IT support, you rarely do binary math on a whiteboard—you just need to recognize **five common network sizes** on sight.

Every IPv4 subnet reserves **2 addresses** that you can't assign to normal devices:
- The **Network ID** (first address)
- The **Broadcast address** (last address)

Everything in between is usable for PCs, printers, switches, and gateways.

## The Only Cheat Sheet You Need at Work

| CIDR | Subnet Mask | Total IPs | Usable Hosts | Typical Use Case |
|---|---|---:|---:|---|
| `/24` | `255.255.255.0` | 256 | **254** | Standard Branch Office LAN |
| `/25` | `255.255.255.128` | 128 | **126** | Splitting one floor into two VLANs |
| `/26` | `255.255.255.192` | 64 | **62** | One department (e.g., Finance, Guest Wi-Fi) |
| `/28` | `255.255.255.240` | 16 | **14** | Small server cluster, CCTV rack, or lab |
| `/30` | `255.255.255.252` | 4 | **2** | Point-to-point router or ISP uplink |

## Real-World Example: Planning Branch A
Suppose **Branch A** gets `10.10.20.0/24`:
- **Network ID:** `10.10.20.0` (cannot assign)
- **Default Gateway:** `10.10.20.1`
- **Usable Range:** `10.10.20.2` – `10.10.20.254`
- **Broadcast:** `10.10.20.255` (cannot assign)

Meanwhile, the ISP hands your firewall a `/30` link (`192.0.2.0/30`):
- **Network ID:** `192.0.2.0`
- **ISP Gateway:** `192.0.2.1`
- **Your Firewall WAN IP:** `192.0.2.2`
- **Broadcast:** `192.0.2.3`

Exactly two usable IPs—one for their router, one for yours. No wasted addresses.

## Why Overlapping Subnets Break VPNs
If **Branch A** uses `192.168.1.0/24` and **Branch B** *also* uses `192.168.1.0/24`, connecting them with a Site-to-Site VPN turns into a routing conflict. A PC at Branch A trying to reach `192.168.1.50` assumes it's sitting on the local LAN and never sends the packet down the tunnel.

That's why multi-branch networks give every site its own clean subnet—like `10.10.10.0/24` for Branch A and `10.10.20.0/24` for Branch B.

## Quick Check on Windows
Run this in PowerShell to inspect your current IP and prefix length (`/24`, `/25`, etc.) in one line:

```powershell
Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" } | Select-Object InterfaceAlias, IPAddress, PrefixLength
