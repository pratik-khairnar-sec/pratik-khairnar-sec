<p align="center">
  <img src="assets/banner-v4.svg" width="100%" alt="Pratik Khairnar — Web & API Penetration Tester & Offensive Security Engineer" />
</p>

<p align="center">
  <img src="assets/headline.svg" width="100%" alt="Pratik Khairnar — Offensive Security Specialties" />
</p>

<p align="center">
  <a href="https://pratikkhairnarsec.web.app/"><img src="https://img.shields.io/badge/Portfolio-pratikkhairnarsec.web.app-9f2b36?style=for-the-badge&logo=google-chrome&logoColor=white" alt="Live Portfolio"></a>
  <a href="https://linkedin.com/in/pratik-khairnar-sec/"><img src="https://img.shields.io/badge/LinkedIn-Connect-2a161a?style=for-the-badge&logo=linkedin&logoColor=e4848d" alt="LinkedIn"></a>
  <a href="mailto:pratik.khairnar.sec@gmail.com"><img src="https://img.shields.io/badge/Email-Contact-7f1d28?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>
  <a href="https://github.com/pratik-khairnar-sec?tab=repositories"><img src="https://img.shields.io/badge/GitHub-10%20Public%20Repos-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"></a>
</p>

<p align="center">
  <b><a href="#-live-telemetry--activity">Telemetry</a></b> •
  <b><a href="#-tooling-spotlight">Spotlight</a></b> •
  <b><a href="#-experience--law-enforcement-casework">Experience</a></b> •
  <b><a href="#-burp-extension-architecture-roletrace">RoleTrace</a></b> •
  <b><a href="#-complete-offensive-security-arsenal">Arsenal</a></b> •
  <b><a href="#-engineering-deep-dives">Deep Dives</a></b> •
  <b><a href="#-certifications--education">Credentials</a></b>
</p>

---

> [!IMPORTANT]
> **Open to Full-Time Roles:** `AppSec Engineer` · `Web & API Penetration Tester (VAPT)` · `Product Security Engineer`  
> **Base:** Pune, Maharashtra, India *(Open to Worldwide Relocation & Remote)*  
> **Credentials:** **CEH v13** (EC-Council Exam ID: `ECC8042517936` · ANSI/ISO/IEC 17024) · **CCNA** · **B.Tech CSE (Cyber Security & Forensics, 2023–2027)**  
> **Direct:** [pratik.khairnar.sec@gmail.com](mailto:pratik.khairnar.sec@gmail.com) · [pratikkhairnarsec.web.app](https://pratikkhairnarsec.web.app/) · [Responsible Disclosure](SECURITY.md)

Offensive Security Engineer and **CEH v13** practitioner focused on **manual Web & REST API penetration testing** (BOLA/IDOR, BFLA, OAuth/JWT, business logic, blind injection) and **custom offensive tool engineering** in **Java 17/21** (Burp Suite Montoya API) and **Python 3**. Grounded in **15+ live cybercrime investigations** with the Cyber Police Station, Nashik Police Commissionerate under **ISO/IEC 27037**.

---

## 📊 Live Telemetry & Activity

<p align="center">
  <img src="assets/telemetry.svg" width="100%" alt="Live Public Repository Telemetry — auto-synced via GitHub Actions" />
</p>

<p align="center">
  <img src="assets/activity.svg" width="100%" alt="12-Week GitHub Contribution Velocity — GraphQL live" />
</p>

*All charts are self-hosted SVGs regenerated every 3 hours by GitHub Actions ([sync_repos.py](scripts/sync_repos.py)) directly from the GitHub REST & GraphQL APIs — zero third-party card servers.*

---

## ⚡ Tooling Spotlight

<p align="center">
  <img src="assets/arsenal-cards.svg" width="100%" alt="Public Security Tools Spotlight" />
</p>

---

## 💼 Experience & Law Enforcement Casework

### Penetration Testing Intern (VAPT) — Cyber Warfare Intelligence Lab (OPC) Pvt. Ltd.
*Nov 2026 – Dec 2026*
- **Web & API Security Testing:** Performed manual testing of authorised web applications, APIs and networks for OWASP Top 10 flaws: injection, broken authentication, access control (IDOR/BOLA), XSS, SSRF and security misconfiguration.
- **Recon & Scanning:** Mapped attack surface and entry points using **Nmap**, **Nessus/OpenVAS**, **OWASP ZAP** and **Burp Suite**.
- **Verification & Reporting:** Validated scanner findings, removed false positives and proved impact with reproducible PoCs (**Burp Suite**, **SQLMap**, custom scripts); rated with **CVSS v3.1**, mapped to **OWASP Top 10**, reported with evidence and remediation.
- **Retesting & Collaboration:** Supported senior testers, retested fixes to confirm closure and stayed within scope and RoE.

### Cyber Crime & Digital Forensics Intern — Cyber Police Station, Nashik Police Commissionerate
*Jan 2026 – May 2026 · Nashik, Maharashtra, India*
- **Live Investigations:** Supported **15+ live cybercrime, server intrusion, identity theft, and financial fraud cases** with **ISO/IEC 27037** chain-of-custody rigor.
- **Network Reconstruction:** Dissected Wireshark PCAP streams to reconstruct malicious HTTP/TCP sessions, isolate payload delivery paths, and trace C2 traffic.
- **Mobile & Telecom Triage:** Triaged suspicious Android APKs and correlated **CDR/IPDR** records with banking logs to assist officers in formal charge-sheet preparation.

### Offensive Security Tool Architect & Independent Researcher
*2023 – Present · Pune, Maharashtra, India*
- Built and maintained **9 public offensive security, recon, and digital forensics suites** across **Java 17/21**, **Python 3**, and **Chrome Manifest V3**, shipped with automated CI verification and reproducible local-lab testing.

---

## 🛡️ Burp Extension Architecture: RoleTrace

> **Autonomous Multi-Tenant Authorization, BOLA/IDOR & Secret Analysis Engine for Burp Suite**  
> *Pure PortSwigger Montoya API (`2026.7`) · Java 17/21 · `v3.4.1`* · **[Interactive Catalog](https://pratik-khairnar-sec.github.io/RoleTrace/)** · **[Source](https://github.com/pratik-khairnar-sec/RoleTrace)** · **[Download JAR](https://github.com/pratik-khairnar-sec/RoleTrace/releases/latest)**

<p align="center">
  <img src="assets/roletrace-pipeline.svg" width="100%" alt="RoleTrace Event-Driven Montoya Pipeline" />
</p>

- **3-Way Differential IDOR / BOLA Engine:** Cross-actor replay across Victim, Attacker, and Anonymous sessions with Soft-200 error filtering (OWASP API1:2023, API5:2023).
- **34 Formal Invariants:** `32` per-actor + `2` global checks covering OTP replay, reset-token single use, session fixation, logout invalidation, race windows, and JWT integrity (`alg:none`, key confusion).
- **30+ Secret Detection Rules & 16 ATO Chains:** Flags leaked cloud/LLM/payment credentials and correlates discrete flaws into multi-step Account Takeover graphs.

---

## 🛡️ Complete Offensive Security Arsenal

<!-- START_PORTFOLIO -->
| Framework / Tool | Core Functionality | Version | Category | Interactive Demo | Repository |
|---|---|---|---|---|---|
| **RoleTrace** | Pure Burp Suite Montoya API extension: 34 Invariants, 30+ Secret Rules, 16 ATO Chains (Java 17/21) | `v3.4.1` | 🛡️ Burp Extension | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/RoleTrace/) | [`RoleTrace`](https://github.com/pratik-khairnar-sec/RoleTrace) |
| **Cybersecurity Portfolio & Showcase** | Official Interactive Cybersecurity Portfolio & VAPT Engineer Showcase | `Live` | 🌐 Live Portfolio | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/portfolio/) | [`portfolio`](https://github.com/pratik-khairnar-sec/portfolio) |
| **ForensicForge** | Digital forensics and data recovery suite (NTFS/FAT32/exFAT carving, safe repair & SHA-256 manifests) | `v5.1.6` | 🧬 Forensics | [📦 Latest release](https://github.com/pratik-khairnar-sec/ForensicForge/releases/latest) | [`ForensicForge`](https://github.com/pratik-khairnar-sec/ForensicForge) |
| **BlindStrike** | Time-Based & Boolean Blind SQLi framework with IQR baseline latency calibration | `v8.0.0` | 🛡️ AppSec | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/BlindStrike/) | [`BlindStrike`](https://github.com/pratik-khairnar-sec/BlindStrike) |
| **Reflectra** | Context-aware XSS scanner with headless Chrome confirmation & ScopeGuard | `v8.0.0` | 🛡️ AppSec | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/Reflectra/) | [`Reflectra`](https://github.com/pratik-khairnar-sec/Reflectra) |
| **ReconForge** | Enterprise Bug Bounty & VAPT Multi-Target Framework (30 Master Phases, 53,077+ Dorks) | `v5.0.0` | ⚡ Framework | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/ReconForge/) | [`ReconForge`](https://github.com/pratik-khairnar-sec/ReconForge) |
| **CORSair** | Cross-Origin Request Security Analysis & PoC Engine with entropy leak detection | `v3.0.0` | 🛡️ AppSec | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/CORSair/) | [`CORSair`](https://github.com/pratik-khairnar-sec/CORSair) |
| **WaybackLens** | High-Performance Wayback Machine CDX Recon & Triage Chrome Extension (Manifest V3) | `v2.0.0` | 🔎 OSINT | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/wayback-lens/) | [`wayback-lens`](https://github.com/pratik-khairnar-sec/wayback-lens) |
| **EndpointFinder** | Autonomous Chrome Extension for deep client-side JS endpoint & parameter extraction | `v10.0.0` | 🔎 Recon | [🌐 Live Demo](https://pratik-khairnar-sec.github.io/endpoint-finder-extension/) | [`endpoint-finder-extension`](https://github.com/pratik-khairnar-sec/endpoint-finder-extension) |
<!-- END_PORTFOLIO -->

---

## 🔬 Engineering Deep Dives

| Engineering Problem | Implemented Solution | Repository |
|---|---|---|
| **Network jitter causes false positives in time-based Blind SQLi** | `time.perf_counter()` telemetry, IQR baseline calibration, WAF/tarpit guards, and 2-round interleaved `A/B/A/B` confirmation | [`BlindStrike`](https://github.com/pratik-khairnar-sec/BlindStrike) |
| **XSS scanners flood reports with unexecuted reflections** | Context-aware probing + lazy headless Chrome dialog interception, `about:blank` isolation, ScopeGuard, hash-chained audit logs, and SARIF 2.1.0 export | [`Reflectra`](https://github.com/pratik-khairnar-sec/Reflectra) |
| **Deleted files and corrupted disk images lose evidentiary integrity** | Single-file Python recovery for NTFS/FAT32/exFAT carving, interrupted-read retries, duplicate-location tracking, and SHA-256 case manifests | [`ForensicForge`](https://github.com/pratik-khairnar-sec/ForensicForge) |
| **Disorganized bug bounty recon workflows** | 100% client-side offline workspace organizing 30 master recon phases and 53,077+ structured dorks | [`ReconForge`](https://github.com/pratik-khairnar-sec/ReconForge) |

More technical notes and research writeups: **[pratikkhairnarsec.medium.com](https://pratikkhairnarsec.medium.com/)**

---

## 🛠️ Technical Competency & Stack

| Domain | Core Capabilities |
|---|---|
| **Standards & Governance** | OWASP Top 10 (2021) · OWASP API Top 10 (2023) · WSTG v4.2 · ASVS v4.0 · NIST SP 800-115 · CVSS v3.1 · SARIF 2.1.0 |
| **Authorization & Identity** | BOLA/IDOR · BFLA · Multi-Tenant Isolation · OAuth 2.0 / OIDC · JWT Tampering (`alg:none`, key confusion) · Session Lifecycle |
| **Injection & Browser Security** | Time/Boolean Blind SQLi · DOM/Reflected/Stored XSS · SSRF · CORS (ACAO/ACAC) · CSP Bypass · Host Header Injection |
| **Digital Forensics** | ISO/IEC 27037 Chain of Custody · NTFS/FAT32/exFAT Carving · Wireshark PCAP Dissection · Android APK & CDR/IPDR Correlation |

<p align="left">
  <img src="https://img.shields.io/badge/Java%2017%2F21-Montoya%20API-2a161a?style=for-the-badge&logo=openjdk&logoColor=e4848d" alt="Java 17/21">
  <img src="https://img.shields.io/badge/Python%203-Security%20Engineering-2a161a?style=for-the-badge&logo=python&logoColor=e4848d" alt="Python 3">
  <img src="https://img.shields.io/badge/JavaScript-Manifest%20V3%20%2F%20DOM-2a161a?style=for-the-badge&logo=javascript&logoColor=e4848d" alt="JavaScript">
  <img src="https://img.shields.io/badge/Burp%20Suite%20Pro-Extension%20Dev-7f1d28?style=for-the-badge&logo=burp-suite&logoColor=white" alt="Burp Suite Pro">
  <img src="https://img.shields.io/badge/Kali%20Linux-WSL2-1a1113?style=for-the-badge&logo=kali-linux&logoColor=e4848d" alt="Kali Linux">
  <img src="https://img.shields.io/badge/Wireshark-PCAP%20Analysis-1a1113?style=for-the-badge&logo=wireshark&logoColor=e4848d" alt="Wireshark">
  <img src="https://img.shields.io/badge/Bash-Automation-1a1113?style=for-the-badge&logo=gnu-bash&logoColor=e4848d" alt="Bash">
  <img src="https://img.shields.io/badge/Docker-Sandboxes-1a1113?style=for-the-badge&logo=docker&logoColor=e4848d" alt="Docker">
</p>

---

## 📜 Certifications & Education

| Credential / Degree | Issuing Body | Verification & Details |
|---|---|---|
| **Certified Ethical Hacker (CEH v13)** | EC-Council | Exam ID: `ECC8042517936` · ANSI/ISO/IEC 17024 Accredited · [Verify](https://pratikkhairnarsec.web.app/#certifications) |
| **Cisco Certified Network Associate (CCNA)** | Cisco Networking Academy | Routing, Switching, TCP/IP, IPv4/IPv6 Subnetting, VLAN Segmentation |
| **B.Tech CSE (Cyber Security & Forensics)** | Sandip University, Nashik | 2023 – 2027 · Semester 6 GPA: `7.42 / 10` |

---

## 📬 Security Policy & Contact

- **Responsible Disclosure:** See [SECURITY.md](SECURITY.md) — private email reporting for any issue in my public tools.
- **Email:** [pratik.khairnar.sec@gmail.com](mailto:pratik.khairnar.sec@gmail.com)
- **Portfolio & Resume:** [pratikkhairnarsec.web.app](https://pratikkhairnarsec.web.app/)
- **LinkedIn:** [linkedin.com/in/pratik-khairnar-sec](https://linkedin.com/in/pratik-khairnar-sec/) · **X:** [@PratikSec](https://x.com/PratikSec) · **Medium:** [@pratikkhairnarsec](https://pratikkhairnarsec.medium.com/)

<p align="center"><sub>Pune, Maharashtra, India · Open to Worldwide Relocation &amp; Remote Security Engineering Roles</sub></p>
