---
title: "TCP vs. UDP: Why Ping Works While VoIP or Video Stutters"
published: true
description: "Why your ping shows 0% loss while voice calls sound robotic—and how TCP, UDP, and ICMP behave completely differently on real office links."
tags: networking, itsupport, sysadmin, tutorial
series: "30 Days of Practical Networking"
publish_date: "2026-12-23"
cover_image: "https://raw.githubusercontent.com/kirankumarwq/30_days-post-/main/images/day-04.png"
---

A classic IT support trap at **Branch A**: a user complains that video meetings freeze and VoIP calls sound robotic. You open a terminal, run `ping 203.0.113.10`, and get back four tidy replies at 22 ms with **0% packet loss**.

*"Looks fine on my end,"* is the worst possible answer—because **ping doesn't even use TCP or UDP**. It uses **ICMP**, and modern networks treat ICMP, TCP, and UDP very differently.

## TCP: Guaranteed Delivery (Slow When Things Drop)
**Transmission Control Protocol (TCP)** is built for accuracy. Before sending data, it establishes a **3-way handshake** (`SYN` → `SYN-ACK` → `ACK`), numbers every packet, and asks the receiver to confirm each batch arrived intact.

If a packet goes missing on the wire:
- TCP pauses, waits, and **retransmits** the missing piece.
- Your browser never renders a half-corrupted webpage—it just waits a fraction of a second longer.

**Best for:** Web browsing (`HTTPS`), email, SSH, RDP, and file downloads.

## UDP: Low-Latency Speed (No Waiting Around)
**User Datagram Protocol (UDP)** skips the handshake, sequence checks, and retransmissions completely. The sender fires packets in a continuous stream and never asks if they arrived.

Why would anyone want that? Because during a live voice call, **a missing syllable from two seconds ago is useless**. Waiting to retransmit old audio would wreck the whole conversation.

**Best for:** VoIP calls, live video calls, DNS lookups, and online gaming.

## Why Ping Can Look Green While Calls Stutter
| Protocol | Handshake? | Retransmits Lost Packets? | What Users Feel on a Flaky Link |
|---|---|---|---|
| **ICMP** (`ping`) | No | No | Might look totally fine at 4 tiny packets |
| **TCP** (Web/Files) | Yes (`SYN/ACK`) | Yes | Slight loading pauses, downloads slow down |
| **UDP** (VoIP/Video) | No | No | Choppy audio, robotic voice, frozen frames |

Two things routinely hide behind a "clean" 4-packet ping:
1. **Jitter (uneven delay):** If ping jumps between `18 ms` and `190 ms`, TCP handles it easily by buffering, while UDP voice packets arrive out of order and get dropped as "late."
2. **Micro-bursts of loss:** A 4-ping test finishes in 4 seconds and can easily miss a 1%–3% packet loss spike that ruins a 20-minute call.

## Quick PowerShell Check for Jitter & Real TCP Reachability
Instead of trusting four pings, measure sustained latency variation and test actual TCP port connectivity:

```powershell
# Run 25 pings to spot jitter spikes (don't stop at 4!)
Test-Connection 203.0.113.10 -Count 25 | Select-Object Address, Latency

# Verify a real TCP port (e.g., HTTPS 443) instead of ICMP only
Test-NetConnection example.com -Port 443
```

If `Latency` jumps wildly across those 25 replies—even with 0% loss—you've just found why VoIP and video are stuttering. Check **Wi-Fi interference**, **saturated uplink bandwidth**, or **QoS settings** before blaming the server.
