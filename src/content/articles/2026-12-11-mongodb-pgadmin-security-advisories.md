---
title: "New Canadian Cyber Centre Notices Flag MongoDB Driver and pgAdmin Security Updates"
description: "Two December 11 notices identify affected MongoDB Python Driver and pgAdmin versions. A separate pgAdmin 4 release issued the previous day contains fixes for 14 security vulnerabilities."
pubDate: 2026-12-11
updatedDate: 2026-12-11
organization: "Canadian Centre for Cyber Security"
province: "Federal"
category: "vulnerability"
confirmationStatus: "officially-reported"
status: "published"
sources:
  - title: "Cyber Centre MongoDB security advisory AV26-1261"
    url: "https://www.cyber.gc.ca/en/alerts-advisories/mongodb-security-advisory-av26-1261"
    sourceType: "official"
  - title: "MongoDB Python Driver security advisory GHSA-h32m-hh92-jhj8"
    url: "https://github.com/mongodb/mongo-python-driver/security/advisories/GHSA-h32m-hh92-jhj8"
    sourceType: "vendor"
  - title: "MongoDB Python Driver issue — out-of-bounds read in BSON array decoding"
    url: "https://jira.mongodb.org/browse/PYTHON-6256"
    sourceType: "vendor"
  - title: "Cyber Centre PostgreSQL security advisory AV26-1262"
    url: "https://www.cyber.gc.ca/en/alerts-advisories/postgresql-security-advisory-av26-1262"
    sourceType: "official"
  - title: "pgAdmin 4 v9.20 released"
    url: "https://www.postgresql.org/about/news/pgadmin-4-v920-released-3481/"
    sourceType: "vendor"
  - title: "pgAdmin 4 version 9.20 release notes"
    url: "https://www.pgadmin.org/docs/pgadmin4/latest/release_notes_9_20.html"
    sourceType: "vendor"
history:
  - date: 2026-12-11
    note: "Published from Cyber Centre advisories dated December 11 and upstream MongoDB and pgAdmin release information. Exact affected-version details are attributed to the issuing sources."
---

## What happened

The Canadian Centre for Cyber Security published two software security notices dated **December 11, 2026**:

- **AV26-1261** identifies vulnerabilities affecting the MongoDB Python Driver.
- **AV26-1262** identifies vulnerabilities affecting pgAdmin 4 versions before 9.20.

The pgAdmin notice follows the release of **pgAdmin 4 version 9.20 on December 10**. The pgAdmin Development Team says that release includes fixes for 14 security vulnerabilities.

These are software vulnerability notices, not reports of a confirmed breach or service disruption in Canada.

## MongoDB Python Driver

The Cyber Centre's AV26-1261 lists the MongoDB Python Driver at versions **prior to or equal to 4.20.2** as affected. The notice points readers to two upstream issues:

- An out-of-bounds read in BSON array decoding. MongoDB's issue tracker records this as fixed in version 4.20.2.
- A GridFS issue involving the `delete_by_name` and `rename_by_name` methods accepting query criteria where a filename is expected. The vendor's GitHub security advisory lists affected PyMongo versions from 4.12 up to, but not including, 4.20.2, and identifies 4.20.3 as the patched release.

Because the Cyber Centre notice groups the driver issues and the upstream records describe different fixes, administrators should compare their installed version with both vendor advisories. The published GridFS advisory identifies **4.20.3** as the patched release for that issue; do not assume that resolving one issue necessarily resolves the other.

Applications that call the affected GridFS methods with externally supplied values deserve particular review. The vendor describes a case where a non-string value passed as a filename may be interpreted as query criteria, potentially causing unintended file deletion or renaming.

## pgAdmin 4

The Cyber Centre's AV26-1262 identifies **pgAdmin 4 versions before 9.20** as affected.

The pgAdmin Development Team announced version **9.20 on December 10, 2026**, stating that the release includes fixes for 14 security vulnerabilities, CVE-2026-145782 through CVE-2026-145795. The release notes describe issues involving server-mode storage isolation, authentication and multi-factor authentication checks, permissions, redirects, and command execution paths.

Administrators should review the release notes against the way pgAdmin is deployed. Server-mode installations should receive particular attention because several of the listed fixes concern authorization, user separation, and server-side operations.

## What is confirmed — and what is not

The Cyber Centre confirms that the affected products and version ranges are the subject of its advisories. MongoDB's upstream advisory and issue tracker, along with the pgAdmin release announcement and release notes, provide further technical and remediation context.

The notices do not establish that these vulnerabilities have been exploited against a Canadian organization. This report does not infer exploitation or compromise from the existence of a vulnerability advisory.

## Recommended actions

For MongoDB Python Driver users:

- Inventory applications and environments that package PyMongo or use the MongoDB Python Driver.
- Compare installed versions with both upstream MongoDB records, not just the summary version range in the Cyber Centre notice.
- Upgrade to a release that contains the relevant fixes. The published GridFS advisory identifies 4.20.3 as patched for that issue.
- Review application code that passes request-derived or otherwise untrusted values into GridFS filename methods; enforce string validation where those methods are used.

For pgAdmin administrators:

- Upgrade to pgAdmin 4 version 9.20 or a later supported security release.
- Review the 9.20 release notes for the fixes that apply to the deployment mode and enabled features.
- Verify that the update completed and that authentication, authorization, and administrative access controls continue to work as expected.

Organizations should follow the vendor instructions for their specific platform and deployment.

## Sources and updates

The primary reporting basis is the Canadian Cyber Centre's AV26-1261 and AV26-1262 notices, supplemented by the linked MongoDB vendor records and pgAdmin's release announcement and documentation.

This report will be updated if the issuing authorities or vendors publish material corrections or new affected-version guidance.
