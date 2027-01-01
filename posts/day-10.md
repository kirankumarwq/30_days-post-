---
title: "How to Read NO_PROPOSAL_CHOSEN in 60 Seconds"
published: true
description: "Quickly decode and resolve the IPsec NO_PROPOSAL_CHOSEN error across your site-to-site VPN tunnels."
tags: networking, vpn, sysadmin, powershell
series: "30 Days of Practical Networking"
publish_date: "2027-01-01"
cover_image: "https://raw.githubusercontent.com/kirankumarwq/30_days-post-/main/images/day-10.png"
---

If you manage site-to-site VPNs, you have likely encountered this cryptic log entry:

`received NO_PROPOSAL_CHOSEN notify error`

Your tunnel goes down, connectivity halts, and users start calling. The good news: this error message is not random hardware failure or dropped packets. It is an explicit, polite rejection sent by an IPsec peer.

Here is how to read, locate, and fix the mismatch in 60 seconds.

### What the Error Actually Means

During an IPsec negotiation, the initiator sends an "offer" containing cryptographic parameters. The responder inspects this list against its own local policy.

If the responder cannot find a single matching suite between what was offered and what it accepts, it terminates negotiation and replies with `NO_PROPOSAL_CHOSEN`. In plain English, the remote peer is saying: *"I see what you want to use, but my policy allows none of those options."*

### Step 1: Identify Phase 1 vs. Phase 2

Before changing any configuration, verify which phase generated the alert:

- **Phase 1 (IKE SA / Main Mode):** The peers fail to establish the initial secure management channel. The mismatch involves encryption, hashing, Diffie-Hellman (DH) group, pre-shared keys, or authentication methods.
- **Phase 2 (Child SA / Quick Mode):** Phase 1 succeeded, but the peers disagreed on data security parameters or routing definitions. This mismatch usually involves ESP encryption/integrity algorithms, Perfect Forward Secrecy (PFS) settings, or Traffic Selectors (Proxy IDs).

### Step 2: Run the 60-Second Audit

Compare your gateway configuration side-by-side. Suppose Branch A (`198.51.100.1`) connects to Branch B (`203.0.113.2`). Both ends must agree on every parameter.

| Setting | Branch A (Initiator) | Branch B (Responder) | Resolution |
| :--- | :--- | :--- | :--- |
| **Phase 1 Encryption** | AES-CBC-256 | AES-GCM-256 | Align ciphers to match on both sides. |
| **Phase 1 Integrity** | SHA-256 | SHA-384 | Change Branch A or B to use identical hash algorithms. |
| **DH Group** | Group 14 (2048-bit) | Group 19 (ECP-256) | Match the Diffie-Hellman group on Phase 1 policies. |
| **Phase 2 PFS** | Enabled (Group 14) | Disabled | Align PFS groups or disable PFS on both gateways. |
| **Traffic Selectors** | `10.0.1.0/24` <-> `10.0.2.0/24` | `0.0.0.0/0` <-> `0.0.0.0/0` | Match exact subnet masks or switch to route-based VTI. |

> **Pro Tip:** In policy-based VPNs, non-matching subnets (Traffic Selectors) frequently trigger `NO_PROPOSAL_CHOSEN` during Phase 2 even when cryptographic suites match perfectly.

### Step 3: Verify Proposals via PowerShell CLI

If you run Windows Server or need to inspect IPsec policies directly on an endpoint, you can query active cryptographic proposals using PowerShell instead of clicking through legacy GUI menus.

Run the following commands to check the configured main-mode and quick-mode cryptographic sets:

```powershell
# Check Phase 1 (Main Mode) allowed crypto proposals
Get-NetIPsecMainModeCryptoSet | Select-Object Name, Proposals

# Check Phase 2 (Quick Mode) allowed crypto proposals
Get-NetIPsecQuickModeCryptoSet | Select-Object Name, Proposals

# Inspect active security associations toward Branch B
Get-NetIPsecQuickModeSA | Where-Object { $_.PeerAddress -eq '203.0.113.2' }
```

For remote network devices using route-based tunnels, use your platform's show command (such as `show crypto ikev2 sa detail` or `show log vpn`) to confirm the specific proposal ID that failed negotiation.

### Summary Checklist

When `NO_PROPOSAL_CHOSEN` strikes, follow this rapid sequence:

1. **Check the timestamp:** Determine if negotiation failed during Phase 1 (IKE) or Phase 2 (ESP/Child SA).
2. **Compare the big five:** Encryption (AES), Hash/Integrity (SHA), DH Group, Lifetime values, and PFS.
3. **Inspect Traffic Selectors:** Confirm local and remote subnets are mirror images of each other.

Once both endpoints speak the exact same cryptographic dialect, your tunnel will establish immediately.
