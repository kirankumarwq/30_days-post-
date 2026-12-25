---
title: "Static IP vs. DHCP vs. DHCP Reservation"
published: true
description: "Stop fighting IP conflicts on office printers and cameras. Here is when to use a true Static IP, standard DHCP, or a DHCP Reservation."
tags: networking, itsupport, sysadmin, tutorial
series: "30 Days of Practical Networking"
publish_date: "2026-12-24"
cover_image: "https://raw.githubusercontent.com/kirankumarwq/30_days-post-/main/images/day-05.png"
---

Nothing derails a Monday morning at **Branch A** faster than an **IP address conflict**. Someone manually types `10.0.10.50` onto a new printer, forgets to exclude it from the DHCP pool, and a laptop gets handed the exact same IP an hour later. Now both devices drop off the network randomly.

Most of those headaches disappear the moment you pick the right assignment method for each device.

## 1. Static IP (Manually Typed on the Device)
You log into the device itself and type in the IP address, subnet mask, default gateway, and DNS servers by hand. The device doesn't ask anyone for permission—it keeps that IP even if the DHCP server goes offline.

- **Best for:** Core infrastructure that *must* stay reachable if DHCP is down—routers, firewalls, managed switches, domain controllers, and critical servers.
- **Golden rule:** Always keep static IPs **outside** your DHCP pool (e.g., DHCP hands out `10.0.10.100`–`10.0.10.220`, while static devices live in `10.0.10.1`–`10.0.10.50`).

## 2. Standard DHCP (Auto-Assigned & Temporary)
The router or server dynamically leases an available IP from a pool for a set time (for example, 8 hours or 24 hours). When the lease expires or a device disconnects for a while, that IP can be recycled to someone else.

- **Best for:** Staff laptops, desktops, mobile phones, and guest Wi-Fi devices.
- **Downside:** The IP can change, which breaks hardcoded shortcuts like mapping a printer by raw IP address.

## 3. DHCP Reservation (The Sweet Spot for IT Admins)
You leave the device set to **Obtain an IP automatically (DHCP)**, and on the router or DHCP server you pin its **MAC address** (e.g., `00:1A:2B:3C:4D:5E`) to a fixed IP (e.g., `10.0.10.50`).

Every time that printer or camera boots up, DHCP automatically hands it the **exact same IP**—without risking an accidental duplicate, and without touching the device's own menu if your gateway or DNS ever changes.

- **Best for:** Office printers, IP cameras, access points, biometric terminals, and conference-room TVs.

## Quick Decision Table

| Method | Configured Where? | IP Ever Changes? | Needs DHCP Up to Boot? | Best For |
|---|---|---|---|---|
| **Static IP** | On the device | No | No | Routers, switches, servers |
| **DHCP** | Router/DHCP pool | Yes | Yes | Laptops, phones, guests |
| **DHCP Reservation** | Router/DHCP table (by MAC) | No | Yes | Printers, cameras, APs |

## Handy Windows Commands for Checking & Renewing DHCP
Run these in Command Prompt or PowerShell when troubleshooting a stale lease or grabbing a device's MAC address for a reservation:

```powershell
# Check whether this PC uses DHCP or Static IP, plus its MAC address
ipconfig /all

# Release and request a fresh IP lease from the DHCP server
ipconfig /release
ipconfig /renew
```

Look for **`DHCP Enabled . . . : Yes`** and copy the **`Physical Address`** (MAC) whenever you want to lock a device down cleanly inside your router's reservation table.
