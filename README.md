<p align="center">
  <img src="assets/pratik-khairnar-red.jpg" width="100%" alt="Pratik Khairnar · Web and API security · Digital forensics">
</p>

<p align="center">
  <a href="https://pratikkhairnarsec.web.app/"><img src="assets/portfolio.svg" width="89" alt="Portfolio"></a>
  <a href="https://www.linkedin.com/in/pratik-khairnar-sec/"><img src="assets/linkedin.svg" width="89" alt="LinkedIn"></a>
  <a href="mailto:pratik.khairnar.sec@gmail.com"><img src="assets/email.svg" width="72" alt="Email"></a>
</p>

I’m **Pratik Khairnar**, a final-year B.Tech student in Pune, India. I build Java and Python tools for **application security and digital forensics**. During my internships, I helped a security team verify software fixes and supported officers on **15+ cybercrime investigations**.

[Projects](#selected-work) · [Case studies](#case-studies) · [Experience](#experience) · [Skills](#technical-skills) · [Credentials](#education-and-credentials) · [Contact](#contact)

## Selected work

<!-- START_FEATURED -->
<table>
  <tr>
    <td width="94" align="center"><a href="https://github.com/pratik-khairnar-sec/ForensicForge"><img src="assets/forensicforge-red.jpg" width="78" alt="ForensicForge"></a></td>
    <td><strong><a href="https://github.com/pratik-khairnar-sec/ForensicForge">ForensicForge</a></strong> · <code>Python</code> · <a href="https://github.com/pratik-khairnar-sec/ForensicForge/releases/latest">Release v5.1.6</a><br>Recovers files from disk images and records their locations and checksums. Repairs are saved separately so the original stays intact.</td>
  </tr>
  <tr>
    <td width="94" align="center"><a href="https://github.com/pratik-khairnar-sec/authentix-enterprise"><img src="assets/authentix-red.jpg" width="78" alt="AUTHENTIX Enterprise"></a></td>
    <td><strong><a href="https://github.com/pratik-khairnar-sec/authentix-enterprise">AUTHENTIX Enterprise</a></strong> · <code>Java</code><br>A Burp Suite extension that groups related findings for review. The public repository presents the interface and design.</td>
  </tr>
  <tr>
    <td width="94" align="center"><a href="https://github.com/pratik-khairnar-sec/BlindStrike"><img src="assets/blindstrike-red.jpg" width="78" alt="BlindStrike"></a></td>
    <td><strong><a href="https://github.com/pratik-khairnar-sec/BlindStrike">BlindStrike</a></strong> · <code>Python</code> · <a href="https://github.com/pratik-khairnar-sec/BlindStrike/releases/latest">Release v8.0.0</a><br>Puts baseline and observed response times side by side in an HTML report so reviewers can check the measurements behind a finding.</td>
  </tr>
</table>
<!-- END_FEATURED -->

[Browse the other projects and releases](#more-projects)

## Case studies

Two tests use synthetic disk images with known contents to check whether **ForensicForge** preserves both the files and their origins. These results compare [release v5.1.6](https://github.com/pratik-khairnar-sec/ForensicForge/releases/tag/v5.1.6) with the later [source revision 15d0e87](https://github.com/pratik-khairnar-sec/ForensicForge/commit/15d0e8721b74394830c317a55b649219260ebceb).

<img src="assets/recovery-checks.svg" width="100%" alt="After a read error and cancellation, recovered PNGs rose from zero of one to one of one. For duplicate content, recorded locations rose from one of two to two of two.">

### A completed scan that missed a file

A clean scan found the only PNG on the disk image. Cancelling the scan during a read error caused the saved checkpoint to skip the unread data. The resumed scan reported completion with **zero files recovered**.

The revised scanner retries the earliest unread range when it resumes. It recovered **one PNG**, which the test compared byte for byte with the original. Older checkpoints that discarded the error record still require a fresh scan.

[Read the test results](https://github.com/pratik-khairnar-sec/ForensicForge/blob/15d0e8721b74394830c317a55b649219260ebceb/docs/VALIDATION.md#read-error-followed-by-cancellation) · [Inspect the regression test](https://github.com/pratik-khairnar-sec/ForensicForge/blob/15d0e8721b74394830c317a55b649219260ebceb/test_recovery.py#L1622-L1642)

### One file with two locations

The same PNG appeared at byte offsets **512** and **4,608**. The original export kept only the first location. A reviewer could verify the file contents but had no record of the second copy.

The revised export saves one file and records both offsets against the same SHA-256 digest. Replaying the same block still produces **one file and two locations**. A reviewer can trace each occurrence back to the disk image.

[Review the recorded offsets](https://github.com/pratik-khairnar-sec/ForensicForge/blob/15d0e8721b74394830c317a55b649219260ebceb/docs/VALIDATION.md#duplicate-file-locations) · [Inspect the assertions](https://github.com/pratik-khairnar-sec/ForensicForge/blob/15d0e8721b74394830c317a55b649219260ebceb/test_recovery.py#L1557-L1583)

<details>
<summary><strong>Test results across Ubuntu, Windows and macOS</strong></summary>

The [GitHub Actions run for 15d0e87](https://github.com/pratik-khairnar-sec/ForensicForge/actions/runs/51835226828) used Python 3.12. Each full configuration passed the same 89 tests. Each minimal configuration passed 88 and skipped one optional test.

| Platform | Full test suite |
| --- | --- |
| Ubuntu | [89 passed](https://github.com/pratik-khairnar-sec/ForensicForge/actions/runs/51835226828/job/160253043247) |
| Windows | [89 passed](https://github.com/pratik-khairnar-sec/ForensicForge/actions/runs/51835226828/job/160253043185) |
| macOS | [89 passed](https://github.com/pratik-khairnar-sec/ForensicForge/actions/runs/51835226828/job/160253043268) |

The suite also checks that repairs preserve the original file and that the export history records both file hashes. [Read the preservation test](https://github.com/pratik-khairnar-sec/ForensicForge/blob/15d0e8721b74394830c317a55b649219260ebceb/test_recovery.py#L165).

</details>

<details>
<summary><strong>Performance measurements and their limits</strong></summary>

An [earlier v5.1.5 benchmark](https://github.com/pratik-khairnar-sec/ForensicForge/blob/36fd2bfde637b9b77820bfd5212637aeb0af4901/README.md#measured-15-gb-benchmarks) used a 2,667-file folder on Windows 11 with Python 3.14.7 and a 476 GB NTFS SSD.

| Operation | Elapsed time |
| --- | ---: |
| Read-only verification | 6.99 s |
| Repair preview | 2.40 s |
| Repair with four workers | 2.51 s |

The report marked 1,705 files as verified. It does not account for the other 962 individually, so these timings cannot establish a recovery rate. [Benchmark notes](https://github.com/pratik-khairnar-sec/ForensicForge/blob/15d0e8721b74394830c317a55b649219260ebceb/docs/VALIDATION.md#maintainer-measurements)

</details>

## Experience

### Cyber Warfare Intelligence Lab

**Penetration Testing Intern** · Nov – Dec 2026

- Reviewed web applications and APIs with senior testers and checked automated findings against observed behavior.
- Documented impact, assigned CVSS v3.1 scores and recommended fixes. Retested changes with the team before closing findings.

### Nashik Police Commissionerate

**Cyber Crime and Digital Forensics Intern** · Cyber Police Station · Jan – May 2026

- Matched timestamps in call and IP records with bank transaction logs to help officers reconstruct fraud timelines.
- Reviewed packet captures in Wireshark and documented the chain of custody for digital evidence.

## Technical skills

- **Application security** · Web applications, REST and GraphQL APIs, access control, Burp Suite and Postman.
- **Digital forensics** · Disk images, file recovery, packet analysis, evidence preservation and chain of custody.
- **Software development** · Java, Python, JavaScript, SQL, Bash, Git, Docker and GitHub Actions.
- **Reporting** · Evidence summaries, OWASP classifications, risk scoring and remediation reviews.

## Education and credentials

**B.Tech in Computer Science and Engineering** · Cyber Security and Forensics  
Sandip University, Nashik · 2023–2027

**Certified Ethical Hacker (CEH v13)** · EC-Council · July 2026  
[View my badge](https://github.com/pratik-khairnar-sec/portfolio/blob/main/assets/ceh_badge.png) · [EC-Council verification portal](https://aspen.eccouncil.org/verify) · [Request verification details](mailto:pratik.khairnar.sec@gmail.com?subject=CEH%20verification)

**Networking coursework** · Routing and switching · Cisco Networking Academy

## More projects

<!-- START_PORTFOLIO -->
| Project | Published release |
| --- | --- |
| [Reflectra](https://github.com/pratik-khairnar-sec/Reflectra) · Web security findings and reports | [v8.0.0](https://github.com/pratik-khairnar-sec/Reflectra/releases/latest) |
| [Wayback Lens](https://github.com/pratik-khairnar-sec/wayback-lens) · Web archive browser for Chrome | [v2.0.0](https://github.com/pratik-khairnar-sec/wayback-lens/releases/latest) |
| [Endpoint Hunter](https://github.com/pratik-khairnar-sec/endpoint-finder-extension) · API route inventory for Chrome | [v10.0.0](https://github.com/pratik-khairnar-sec/endpoint-finder-extension/releases/latest) |
| [CORSair](https://github.com/pratik-khairnar-sec/CORSair) · Cross-origin policy reports | [v3.0.0](https://github.com/pratik-khairnar-sec/CORSair/releases/latest) |
| [ReconForge](https://github.com/pratik-khairnar-sec/ReconForge) · Security research workspace | [v5.0.0](https://github.com/pratik-khairnar-sec/ReconForge/releases/latest) |

### GitHub activity

**15** commits across **4** projects in the last 30 days · **15** stars across all **8** listed projects
<!-- END_PORTFOLIO -->

<details>
<summary><strong>How project releases and activity are counted</strong></summary>

The release column follows GitHub’s latest published release for each project. A project README may describe a newer version still in development. GitHub Actions checks for updates every three hours.

The sync excludes private, archived and forked repositories. Automated tests cover duplicate entries, interrupted updates and repeated runs with the same inputs.

The activity summary counts my commits to the listed projects’ default branches over the last 30 days. Stars are cumulative. Both figures exclude this profile and my portfolio site.

[Update workflow](https://github.com/pratik-khairnar-sec/pratik-khairnar-sec/actions/workflows/sync-portfolio.yml) · [Sync script](https://github.com/pratik-khairnar-sec/pratik-khairnar-sec/blob/main/scripts/sync_repos.py) · [Tests](https://github.com/pratik-khairnar-sec/pratik-khairnar-sec/blob/main/tests/test_sync_repos.py)

</details>

## Contact

I’m looking for roles in **application security, security engineering or digital forensics**. I’m open to remote work and relocation.

[Email me](mailto:pratik.khairnar.sec@gmail.com) · [LinkedIn](https://www.linkedin.com/in/pratik-khairnar-sec/) · [Portfolio](https://pratikkhairnarsec.web.app/) · [Back to projects](#selected-work)
