---
name: paloalto-docs-research
description: Answer Palo Alto Networks product questions from current public documentation, with quote, URL and version. Use for Prisma Access, Prisma SD-WAN, Prisma Access Browser, Prisma SASE, PAN-OS, Panorama, GlobalProtect, Cloud Identity Engine, Strata Logging Service, Strata Cloud Manager, ADEM, Prisma AIRS, security subscriptions, SAML, PKI, User-ID and ZTNA.
---

# Palo Alto Networks documentation research

Answer from the vendor's current documentation. This skill holds the method and the entry points, not product facts.

## When to use

- The user asks how a Palo Alto Networks product behaves, is configured, is limited or is supported.
- A design, runbook or troubleshooting step depends on a product statement that needs a source.

## When not to use

- An API call or schema must be checked: use `pan-api-validator`.
- A deployment must be assessed: use `paloalto-design-assessment`.
- A live fault needs a method: use `network-troubleshooting`, and return here for product behaviour.
- The question is general networking and does not depend on the product.

## Inputs

- The question and what the answer will be used for.
- Product, management plane (Strata Cloud Manager, Panorama, or local firewall) and version or release.
- Licence or deployment type if the answer may depend on it.

Read these from the project first. If the answer would differ by product, management plane or version and this is unknown, ask once. If the user cannot say, answer for the current documented release and state that.

## Procedure

1. Restate the question with product, management plane and version. Split compound questions.
2. Check for a private knowledge source. If a knowledge-base skill from a private provider is active in this session, consult it first, cite it as it requires, and keep its content out of public files and web searches. Compare version-dependent statements with the public documentation.
3. Open `references/product-map.md` and choose the entry point. Products are renamed; if a name is not found, search for the current name and mention both.
4. Search the official site for the feature, then open the page itself. Do not answer from a search-result extract. Choose the page for the user's management plane and version, because the same feature can have separate pages.
5. Read the statement in context: prerequisites, notes, limits, supported versions. For behaviour that changed, check the release notes. For support status, check the compatibility matrix and end-of-life page.
6. Take one short quote of the sentence that answers the question, and paraphrase the rest. Record page title, URL, the version the page covers, the "last updated" date if shown, and the access date.
7. Label each statement in the answer:
   - Documented: stated on a cited official page for this version.
   - Documented for another version: cite it and name the version.
   - Inferred: follows from cited statements; show the reasoning.
   - Unverified: not found in the documentation. Include community posts, blogs and memory here.
8. Answer in this order: direct answer, conditions and limits, sources, what is unverified and how to confirm it (lab test, support case or account team). Keep a simple question to a few lines.

Use only public pages from the vendor. Do not use partner-only, leaked or customer material, and do not sign in to a portal. Never include customer names, tenant identifiers, addresses, serial numbers or configuration text in a search query.

## Validation

- Every documented statement has a URL that was opened in this session.
- Version and management plane of the source match the question, or the difference is stated.
- No limit, timer, default, port, menu path or licence rule appears without a source or the label unverified.
- The absence of a statement is reported as "not found in the documentation", not as "not supported".

## If something fails

- No web access: say so, give the entry points from the product map, and label anything offered from memory unverified.
- The page is dynamic or does not load: try the documentation site's own search or the PDF version. Report the page as not read if it still fails.
- Two official pages disagree: quote both, give dates and versions, prefer the more specific and recent one, and recommend confirmation with vendor support.
- Public and private sources disagree: show both and their dates; do not merge them silently.

## Done when

The question has a direct answer with a current official source for the right version, or a clear statement that it was not found, with every remaining claim labelled.
