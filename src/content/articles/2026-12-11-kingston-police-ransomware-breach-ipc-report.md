---
title: "Kingston Police Ransomware Breach: Ontario IPC Details Major Safeguard Failures"
description: "The IPC's December 2026 investigation report examines the 2025 Kingston Police ransomware breach, the highly sensitive records exfiltrated, notification challenges, and five recommendations for stronger safeguards."
pubDate: 2026-12-04
updatedDate: 2026-12-11
organization: "Kingston Police Service Board / Kingston Police"
province: "Ontario"
category: "ransomware"
confirmationStatus: "confirmed"
status: "published"
sources:
  - title: "Information and Privacy Commissioner of Ontario — IPC investigation report: Kingston Police cyberattack exposes inadequate safeguards for protecting sensitive personal information and police records"
    url: "https://www.ipc.on.ca/en/cases-of-note/kingston-police-service-board-cyberattack"
    sourceType: "official"
  - title: "Information and Privacy Commissioner of Ontario — Privacy Complaint Report MR25-00001, Kingston Police Service Board (PDF)"
    url: "https://www.ipc.on.ca/en/media/6877/download?attachment="
    sourceType: "official"
history:
  - date: 2026-12-04
    note: "The IPC published Privacy Complaint Report MR25-00001, documenting its investigation into the January 2025 ransomware breach and making five recommendations."
  - date: 2026-12-11
    note: "Added to the Canadian Cyber Watch Incident Tracker and published as a separate report after review of the IPC investigation."
---

## What happened

The Information and Privacy Commissioner of Ontario (IPC) published Privacy Complaint Report **MR25-00001** on **December 4, 2026**, examining the January 2025 ransomware breach involving the Kingston Police Service Board and Kingston Police.

The IPC report says the threat actor first accessed the police network on **January 1, 2025**, through an employee account using a virtual private network (VPN). Kingston Police detected suspicious network activity on **January 3** and disconnected the network from the internet.

The attack encrypted systems in the police's virtualized server environment. Police estimated that approximately **160 GB of data across 2,700 folders** had been exfiltrated. The affected records included criminal and court dockets, Provincial Offences Act dockets, bail hearing lists, police occurrence records and officer notes, Crown briefs, search warrants, and major case files, including files involving homicide and sexual assault. Some records also contained photographs, videos and fingerprint data.

The IPC report says the threat actor was believed to be affiliated with the RansomHub ransomware operation. That wording is the report's qualified assessment; it should not be presented as a definitive attribution.

## Potentially affected population and information

Police estimated that approximately **310,000 to 380,000 individuals may have been affected**. The IPC states that the precise number could not reasonably be determined without a comprehensive manual review. This is an estimate of the potentially affected population, not a confirmed count of people whose information was individually verified as accessed.

Potentially affected groups included victims, witnesses, complainants, persons of interest, missing persons, individuals involved in criminal or provincial offence investigations or proceedings, and police employees.

The personal information described in the report included names, contact information, dates of birth, physical and mental health information, government-issued identifiers such as social insurance and driver's licence numbers, and financial information.

## What the IPC found

The investigation examined whether the police board had reasonable measures defined, documented and implemented to prevent unauthorized access to records and protect them from inadvertent destruction or damage.

The Commissioner found that, **at the time of the breach**, the police board did not have reasonable measures in place under either requirement.

The report identified several weaknesses:

- **Identity and access management:** The initial VPN access used valid credentials associated with a part-time records clerk who was on temporary leave. The investigation did not determine how the credentials were obtained. The IPC also noted that brute-force activity had been detected but did not establish that it caused the credential compromise.
- **Remote-access protection:** VPN multi-factor authentication was not in place at the time of the breach. The report also identified weaknesses in password requirements and access controls.
- **Network segmentation:** The police acknowledged that segmentation was limited and that access to network resources was broadly available, allowing movement between systems after initial access.
- **Endpoint protection:** Endpoint protection was operating in monitoring rather than prevention mode and was not fully deployed across all systems.
- **Logging and monitoring:** Limited logging and the absence of a centralized security information and event management (SIEM) solution meant that some logs rolled over, restricting reconstruction of early activity.
- **Governance and response planning:** The IPC found gaps in documented risk assessments, system inventories, cybersecurity training and incident-response planning.

These are findings about safeguards at the time of the 2025 breach. They should not be read as a statement that the police have made no improvements since then.

## Containment, recovery and the remaining uncertainty

Kingston Police engaged Deloitte's incident-response team, the Ontario Provincial Police and other cybersecurity specialists. The police restricted network access, reset credentials and introduced improvements that included stronger authentication, VPN multi-factor authentication, restricted remote access, role-based access controls, network segmentation, endpoint protection in prevention mode, expanded monitoring and a SIEM solution.

The police restored the records-management system using a backup dated **November 11, 2024**. As a result, records created between that date and January 3, 2025 could not be fully restored from backup. The report says critical records were reconstructed using officer notes and Crown briefs, while certain non-critical reports were rebuilt from officer notes on request.

The police advised that the threat actor supplied a deletion log that Deloitte and the OPP reviewed. The police considered it highly likely that the exfiltrated data had been deleted, and no ransom was paid. However, the IPC emphasized that neither the deletion log nor monitoring results could conclusively establish that all copies were permanently deleted or never otherwise disclosed. In October 2026, police reported no new notification from the OPP that the exfiltrated records had appeared on monitored dark-web sites.

## Notification and response findings

Kingston Police issued public media releases in January 2025 and notified current employees. Revised public and staff notices were issued on **October 2, 2026**, after the IPC raised concerns about the completeness and clarity of earlier notice materials.

The police estimated that identifying every potentially affected person through a manual review would be impractical. The IPC accepted broad indirect public notice as reasonable in the circumstances, while noting that the revised detailed notices came approximately 21 months after the breach and that the evidence did not fully explain why more detailed notification could not have been provided earlier.

The Commissioner found that the police board's notification response was generally adequate and that its response to the breach was adequate overall. This conclusion coexists with the finding that the safeguards in place before the breach were inadequate.

## Five IPC recommendations

The IPC recommended that the police board:

1. Finalize and implement documented access-management procedures for granting, changing, suspending and removing user access, including during employee leaves, role changes and departures.
2. Establish documented security-log retention requirements and protections for logs needed to investigate incidents.
3. Establish documented procedures for verifying backup integrity and regularly testing restoration of records and systems.
4. Maintain a documented cybersecurity risk-assessment process, including tracking identified vulnerabilities and remediation.
5. Finalize and implement a comprehensive cyber incident-response plan covering detection, containment, investigation, recovery, remediation and notification.

The police board confirmed that it would implement all five recommendations. The IPC requested a written progress update within six months, supported by documentation of completed measures and plans and timelines for outstanding work.

## What is confirmed — and what remains unknown

The IPC report confirms unauthorized access to and exfiltration of records containing personal information. It documents the types of records involved, the police estimate of the potentially affected population, the deficiencies found in pre-incident safeguards, and the Commissioner's conclusions about response and remediation.

The exact number of affected individuals was not established. The investigation did not determine how the valid VPN credentials were obtained. The IPC also could not conclusively verify permanent deletion of every copy of exfiltrated information.

## Why this matters

The report is significant because the compromised records were not limited to routine administrative information. They included sensitive policing and court material relating to victims, witnesses, investigations and employees. The IPC's findings also show how identity and access management, network segmentation, endpoint protection, log retention and tested backups contribute to limiting the impact of a ransomware incident.

The December 2026 report is a material regulatory update about a 2025 incident. Canadian Cyber Watch records it as a confirmed data breach while preserving the distinction between the original attack, the later investigation findings and the measures that remain subject to follow-up.

## Sources and updates

The primary source is the IPC's **Privacy Complaint Report MR25-00001**, dated December 4, 2026. The report and its accompanying public page are linked above. This article reflects the IPC's findings and the information attributed to Kingston Police in that report; it does not independently establish a precise count of affected individuals or definitive attribution to a threat actor.
