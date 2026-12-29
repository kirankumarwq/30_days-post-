---
title: "Ports Every IT Admin Should Know by Heart"
published: true
description: "Essential network ports every IT admin, sysadmin, and support engineer should know for network troubleshooting and security."
tags: sysadmin, networking, security, itpro
series: "30 Days of Practical Networking"
publish_date: "2026-12-29"
cover_image: "https://raw.githubusercontent.com/kirankumarwq/30_days-post-/main/images/day-07.png"
---

Whether you are troubleshooting a failed remote desktop session, configuring an internal firewall, or securing a remote network, understanding default network ports is a foundational skill for IT support engineers and system administrators.

When network traffic fails to reach its destination, knowing which port controls which service allows you to quickly isolate whether the issue stems from local service failures, routing issues, or firewall policies.

Here is a practical breakdown of the essential network ports every IT admin should know by heart.

## Core Infrastructure and Web Ports

These fundamental ports keep network traffic and basic infrastructure requests moving smoothly across your environment:

* **Port 53 (DNS):** Resolves domain names like `example.com` into IP addresses. Uses UDP for standard queries and TCP for zone transfers.
* **Port 80 (HTTP):** Standard unencrypted web traffic.
* **Port 443 (HTTPS):** Encrypted web traffic over TLS/SSL. Essential for secure web application delivery, admin portals, and web APIs.
* **Port 123 (NTP):** Network Time Protocol. Crucial for domain clock synchronization, authentication logs, and security tokens.

## Remote Management and File Transfer

Managing remote servers requires dedicated control channels. Misconfigured ports in this category often lead to service outages or severe security vulnerabilities:

* **Port 22 (SSH / SFTP):** Secure Shell for encrypted command-line remote management and secure file transfer.
* **Port 3389 (RDP):** Remote Desktop Protocol, standard for managing Windows Server and workstation environments.
* **Port 20/21 (FTP):** Legacy File Transfer Protocol. Port 21 handles control commands, while Port 20 processes data transfer.
* **Port 445 (SMB):** Server Message Block. Used extensively for Windows file sharing and domain group policy distribution.

## Directory Services and Mail Ports

Identity management, user authentication, and internal email communication rely on predictable service ports:

* **Port 25 (SMTP):** Simple Mail Transfer Protocol used primarily for server-to-server mail routing.
* **Port 587 (SMTP Submission):** Encrypted mail submission used by client applications to send outgoing mail.
* **Port 389 (LDAP):** Lightweight Directory Access Protocol for directory service queries.
* **Port 636 (LDAPS):** Secure LDAP wrapped in SSL/TLS.
* **Port 88 (Kerberos):** Core protocol for user and computer authentication tickets inside active directory domains.

## Quick Reference Summary Table

| Port | Service | Default Protocol | Common Administrative Purpose |
|---|---|---|---|
| 22 | SSH / SFTP | TCP | Secure CLI administration and file transport |
| 53 | DNS | UDP / TCP | Name resolution across subnets |
| 80 / 443 | HTTP / HTTPS | TCP | Unencrypted vs. encrypted web services |
| 389 / 636 | LDAP / LDAPS | TCP | Unencrypted vs. encrypted directory queries |
| 445 | SMB | TCP | Windows file and printer sharing |
| 3389 | RDP | TCP / UDP | Graphical remote management for Windows |

## Practical CLI Snippet: Testing Port Connectivity

When troubleshooting network paths between Branch A (`10.0.1.0/24`) and Branch B (`10.0.2.0/24`), do not rely on `ping` alone. Firewalls frequently block ICMP ping traffic while leaving application TCP ports open.

Use PowerShell's `Test-NetConnection` cmdlet to verify if a remote service port is responding across internal hosts (`10.0.1.50`) or diagnostic endpoints (`203.0.113.10`):

```powershell
# Test RDP access to a server in Branch A
Test-NetConnection -ComputerName 10.0.1.50 -Port 3389

# Test web interface connectivity on an internal gateway
Test-NetConnection -ComputerName 198.51.100.1 -Port 443

# Check SMB file share accessibility across branches
Test-NetConnection -ComputerName 10.0.2.10 -Port 445
```

On Linux administrative workstations, use `nc` (Netcat) for identical quick checks:

```bash
# Verify SSH connectivity to a test host
nc -zv 192.0.2.10 22
```

## Summary and Security Best Practices

Memorizing these core ports speeds up daily tickets and helps you design cleaner network rules. Keep three basic rules in mind:

1. **Default Deny:** Block all incoming ports by default on perimeter firewalls.
2. **Prefer Secure Alternatives:** Always favor encrypted standard ports (443, 636, 22) over legacy unencrypted options (80, 389, 23).
3. **Isolate Management Services:** Never expose sensitive management ports like 3389 or 22 directly to the open internet; require a VPN or zero-trust gateway.
