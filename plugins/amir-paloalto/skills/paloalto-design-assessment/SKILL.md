---
name: paloalto-design-assessment
description: Assess the design and operational maturity of a Palo Alto Networks deployment (PAN-OS, Panorama, Strata Cloud Manager, Prisma Access or Prisma SD-WAN) from configuration exports and documents, against the vendor's published best practices. Use for a health check, best-practice review, maturity assessment or deployment documentation outline.
---

# Palo Alto Networks design assessment

Compare what is configured with the customer's requirements and the vendor's published guidance, and cite both. This skill provides the method only.

## When to use

- The user asks for a health check, best-practice review or maturity assessment of a Palo Alto Networks deployment.
- An existing deployment needs an outline for its design or as-built documentation.

## When not to use

- One product question: use `paloalto-docs-research`.
- A vendor-neutral topology review: use `network-design-review`.
- An active fault: use `network-troubleshooting`.
- Validation of API code: use `pan-api-validator`.

## Inputs

- Scope: products, sites, tenants or device groups, and what is excluded.
- Requirements: critical applications, availability, compliance and risk tolerance.
- Evidence supplied by the user: configuration exports, reports, diagrams, change and incident records, versions, licences.
- Audience: engineers, management or both. Default: both.

Ask in one message for missing scope and evidence. Do not ask for credentials and do not connect to devices or tenants.

## Procedure

1. Write the scope statement and the question the assessment must answer. Agree the areas to assess. Usual areas: architecture and resilience, management and administrator access, security policy, threat prevention, decryption, identity and authentication, remote access or SASE connectivity, SD-WAN paths and policy, logging and monitoring, lifecycle and operations.
2. Give the user an evidence request per area: item, purpose, how it helps, and format. Look up how to export it for the product and version. Ask for secrets, keys and personal data to be removed. Keep all evidence in the customer's project folder.
3. Register the evidence: id, source, date, scope covered, limitations. Mark each area as full, partial or no evidence. An export shows configuration at one moment, not how traffic behaves.
4. For each area, find the current vendor guidance for the version in use, starting at `https://docs.paloaltonetworks.com/best-practices`, and record title, URL and access date. If a knowledge-base skill from a private provider is active, consult it and cite it; do not copy its content into public files.
5. Assess each guidance point against the evidence: meets, partly meets, does not meet, accepted deviation (with the customer's reason), or not assessable. Guidance is a recommendation; a documented business reason can outweigh it.
6. Write findings: id, title, area, severity, evidence id and location, guidance with URL, consequence for this deployment, recommendation, effort (small, medium, large), and dependency or risk of the change.
   - Critical: exposure or outage risk that exists now and has a direct route to harm.
   - High: an important control or redundancy is missing or not effective.
   - Medium: weakens protection, visibility or recovery.
   - Low: hygiene and consistency.
7. Rate maturity per area only where evidence is full or partial:
   - 1 Initial: depends on individuals, not documented.
   - 2 Defined: documented, applied in part.
   - 3 Managed: applied consistently and reviewed.
   - 4 Optimised: measured, tested and improved regularly.
   Give the reason and evidence for each level. This scale belongs to this skill and is not a vendor rating; say so in the report. Do not average it into one score.
8. Order the recommendations: quick risk reduction, dependencies, larger changes. Recommend testing and a rollback for any change that can interrupt traffic.
9. Report: summary for management (up to one page), scope and evidence limits, strengths, findings by severity, maturity table, roadmap, and areas not assessed.
10. If deployment documentation is wanted, provide this outline with known content and marked gaps: purpose and scope; requirements; architecture and traffic flows; addressing and routing; policy model; identity and certificates; logging and monitoring; resilience and recovery; licences and versions; operations and support; decisions and deviations; open items.

The assessment is read-only. Configuration changes are separate work with separate approval.

## Validation

- Every finding has evidence with a location and a guidance URL opened in this session, or is labelled "professional judgement".
- Every limit, default or version statement is sourced or labelled unverified.
- "No evidence" is never scored as a failure or as a pass.
- Severity reflects this customer's exposure, not only the importance of the guidance.
- The report contains no secrets, and it is stored only in the customer's folder.

## If something fails

- An export cannot be read or is incomplete: list what is missing, assess the rest, and lower the evidence rating of the area.
- No guidance is found for a topic: state this and use a labelled judgement or a neutral standard.
- Guidance and requirements conflict: record a deviation for the owner to accept, with its consequence.
- A critical exposure is found: tell the user at once and do not wait for the full report.

## Done when

The user has findings with evidence and cited guidance, a maturity table with reasons, an ordered roadmap, and a clear list of areas that could not be assessed.
