---
title: "What Actually Happens When You Type a URL (No Fluff)"
published: true
description: "A 5-step walkthrough of DNS, TCP, TLS, and HTTP every IT beginner and support engineer should memorize."
tags: networking, itsupport, cybersecurity, sysadmin
series: "30 Days of Practical Networking"
publish_date: "2026-12-21"
cover_image: "https://raw.githubusercontent.com/kirankumarwq/networking-30-days/main/images/day-01.png"
---

Most networking explanations drown this question in textbook OSI layers. In real-world IT support, you only need a crisp mental model of **five steps**—because every "the website won't open" ticket breaks at one of them.

Let's trace what happens when a user types `https://example.com` into a browser.

## 1. The Browser Checks What It Already Knows
Before touching the network, the browser checks its own cache and the operating system's local DNS cache. If the site was visited a minute ago, it may already know the destination IP address. If not, it asks the network for help.

## 2. DNS Lookup: Turning a Name Into an IP Address
Computers don't route traffic by domain names—they route by IP addresses. Your computer sends a query (usually over UDP port 53) to its configured DNS server—say, your office router at `192.168.1.1` or a public resolver.

That resolver replies with an answer: `example.com` lives at `203.0.113.10`.

**Why this matters at work:** If a user says *"the internet is down"*, and `ping 203.0.113.10` works while `example.com` fails, the link is fine—DNS is broken.

## 3. The TCP Handshake: Opening the Door
Now your browser knows *where* to go (`203.0.113.10`, port `443` for HTTPS). Before sending any webpage data, it establishes a reliable TCP connection using a quick three-way handshake:
- **SYN:** "Hey, can we talk?"
- **SYN-ACK:** "Yes, I'm listening."
- **ACK:** "Great, starting now."

**Why this matters at work:** If this hangs or times out, a firewall rule, routing gap, or dead ISP upstream path is usually blocking the packet before it ever reaches the server.

## 4. The TLS Lock: Securing the Conversation
Because the URL starts with `https://`, the browser and server immediately verify identity and agree on encryption keys using TLS. The server presents its digital certificate for `example.com`. If the system clock is wildly wrong, the certificate expired, or a security appliance is intercepting traffic without a trusted root certificate, the browser stops right here with a warning.

## 5. HTTP Request & Page Load: Fetching the Goods
Only *after* DNS, TCP, and TLS succeed does the browser send the actual `GET /` HTTP request. The server replies with HTML, CSS, JavaScript, and images—and the browser renders the page on screen.

## Try It Yourself in 10 Seconds
Open PowerShell on Windows and run these two commands against an example domain to watch Steps 2 and 3 separately:

```powershell
# Step 2: Check DNS resolution only
Resolve-DnsName example.com

# Step 3: Check if TCP port 443 actually responds
Test-NetConnection example.com -Port 443
