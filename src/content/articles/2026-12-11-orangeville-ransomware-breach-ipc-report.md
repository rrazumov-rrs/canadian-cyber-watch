---
title: "Orangeville Ransomware Breach Exposed Personal Information of About 1,193 People"
description: "An Ontario IPC report details how a ransomware attack exfiltrated about 365 GB from a legacy Town of Orangeville file server and identifies security and records-management weaknesses."
pubDate: 2026-12-02
updatedDate: 2026-12-11
organization: "Corporation of the Town of Orangeville"
province: "Ontario"
category: "ransomware"
confirmationStatus: "confirmed"
status: "published"
sources:
  - title: "Information and Privacy Commissioner of Ontario — Town of Orangeville breach involving unauthorized access to personal information"
    url: "https://www.ipc.on.ca/en/resources/town-orangeville-breach-involving-unauthorized-access-personal-information"
    sourceType: "official"
  - title: "Information and Privacy Commissioner of Ontario — Reported Breach MR25-00048 (letter dated November 16, 2026, PDF)"
    url: "https://www.ipc.on.ca/en/media/6862/download?attachment="
    sourceType: "official"
history:
  - date: 2026-12-02
    note: "The IPC published its public page summarizing the Town of Orangeville breach and linking to the report letter dated November 16, 2026."
  - date: 2026-12-11
    note: "Added to the Canadian Cyber Watch Incident Tracker and published as a separate report after review of the IPC letter."
---

## What happened

The Information and Privacy Commissioner of Ontario (IPC) published a public report page about the Town of Orangeville breach on **December 2, 2026**. The underlying letter, Reported Breach **MR25-00048**, is dated **November 16, 2026**.

The Town's report to the IPC followed a ransomware incident in which a threat actor gained access to part of the Town's network, encrypted core servers and exfiltrated approximately **365 GB of data** from a single file server.

The Town received endpoint-security notifications of suspicious activity on **February 27, 2025**. Its forensic investigation identified the earliest evidence of unauthorized activity on **January 22, 2025**, when a threat actor connected to the Town's VPN from an unknown IP address. The Town reported the incident to the Ontario Provincial Police Cyber Crimes Unit on February 27.

## Information involved

Following its data analysis, the Town identified personal identifying information relating to approximately **1,193 individuals** in the exfiltrated data. The degree of impact varied among individuals. The IPC report lists information that included:

- Social Insurance Numbers and dates of birth.
- Salaries, rates of pay and financial information.
- Driver's licences and health cards.
- Passports and birth certificates.

The Town reviewed more than 80,000 documents on an affected file server and used third-party e-discovery support to identify individuals whose information was potentially impacted.

The IPC report notes that the affected legacy file server held records dating from 2005 to 2023. The Town had transitioned systems to a cloud environment in 2019–2020, but the legacy server had not been decommissioned and its remaining data had not been securely disposed of.

## What the IPC found

The Commissioner found that the Town's security measures at the time of the breach were **not reasonable in the circumstances** and were not adequately configured to prevent unauthorized access to personal information.

The report identified five main areas of concern:

1. **Domain Controller security:** The Town had not implemented dedicated technical and administrative protections for its Domain Controller, a core component of its identity and access environment.
2. **Network segmentation:** Inadequate internal segmentation allowed the threat actor to move laterally after gaining initial access.
3. **Legacy server decommissioning:** A file server that should have been decommissioned after the cloud migration remained accessible and contained sensitive personal information.
4. **Data classification and retention:** Records on the legacy server were not labelled under the Town's retention-schedule codes, making it difficult to determine whether information should already have been securely disposed of.
5. **Privacy and cybersecurity policies:** The Town had not yet finalized a comprehensive suite of privacy and security policies and procedures.

The report also records that the Town had deployed other safeguards before the incident, including endpoint detection and response tooling, network detection, multi-factor authentication for most systems, cybersecurity awareness training, backups and access controls. The IPC's finding was that significant gaps remained despite those measures.

## Containment, notification and recovery

The Town disconnected affected servers, physically disconnected backup devices, engaged a security operations provider and independent cybersecurity specialists, preserved forensic data and reported the incident to the OPP and IPC. The Town restored its main infrastructure using clean backups and reported that regular operations had resumed.

The Town's e-discovery analysis identified approximately 1,193 individuals whose personal information was potentially impacted. Between March 28 and April 17, 2025, it issued 195 notices by email and 879 by mail. The report also describes challenges contacting people whose details were incomplete or outdated, returned mail, and indirect public notices through local media, the Town's website and social media.

The Town offered complimentary credit monitoring to affected individuals. It also engaged breach monitoring; the Town reported that this had not identified misuse of the exfiltrated personal information as of the IPC report.

The Commissioner was satisfied that the Town took reasonable steps to contain the breach, investigate its cause and impact, and notify affected individuals. The IPC closed the file, while noting that it could reopen the matter if additional information warranted further inquiry.

## Remediation and further recommendations

The Town described steps that included rebuilding its environment, enhancing privileged-access controls, reviewing its network architecture and records-retention practices, continuing cybersecurity and records training, conducting further security audits, and increasing internal cybersecurity capacity.

The IPC also recommended further measures, including:

- Adequate network segmentation to isolate critical data assets.
- Phishing-resistant multi-factor authentication across the organization.
- Immutable backups in an offline or segmented environment.
- Comprehensive privacy and cybersecurity policies, reviewed regularly.
- Documented server-decommissioning processes and timelines.
- Encryption at rest for enterprise applications, alongside secure offline backups and encrypted data in transit.

The Town accepted the additional recommendations. The IPC concluded that the Town had responded adequately and had undertaken further measures to strengthen its cybersecurity posture.

## What is confirmed — and what remains unknown

The IPC report confirms unauthorized network access, ransomware encryption, exfiltration of approximately 365 GB and potential impact to personal information relating to approximately 1,193 individuals. It also documents the IPC's findings about safeguards and the Town's response.

The report says the Town's investigation could not identify the root cause that allowed the initial access. It does not establish that the cloud-hosted systems were accessed; the Town's experts did not observe unauthorized access to the cloud or systems hosted there. The report also states that monitoring had not identified misuse of the exfiltrated personal information at the time of the review. That does not establish that misuse is impossible.

## Why this matters

The Orangeville case illustrates how legacy infrastructure and incomplete asset-lifecycle controls can leave sensitive information exposed after an organization has migrated to newer systems. It also shows that multi-factor authentication and endpoint monitoring do not replace the need for protected identity infrastructure, network segmentation, documented records-retention practices and tested recovery arrangements.

The IPC's findings are a material update to the public understanding of the 2025 ransomware incident. Canadian Cyber Watch records it as a confirmed data breach, while distinguishing the Town's pre-incident security deficiencies from the containment, notification and remediation work completed or undertaken afterwards.

## Sources and updates

The primary sources are the IPC's **Reported Breach MR25-00048** letter dated November 16, 2026, and the IPC public page published December 2, 2026. Both are linked above. The article attributes incident details, affected-person estimates and the findings about remediation to those IPC materials.
