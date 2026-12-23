# API families and where their contracts are published

Checked against the public pages on 2026-12-23. Use this file to select the right reference, then confirm every detail there. Do not validate a call from this file alone.

| Family | Start page | Points to confirm |
| --- | --- | --- |
| Strata Cloud Manager | https://pan.dev/scm/docs/home/ | Base URL, access token, role, folder or snippet or device parameter |
| Strata Cloud Manager practice guide | https://pan.dev/scm/docs/api-best-practices/ | Token reuse, order of operations, filters, paging |
| Prisma SASE common services | https://pan.dev/sase/docs/ | Which services share the common authentication and base URL |
| Prisma Access configuration | https://pan.dev/access/docs/prisma-access-config/ | Cloud-managed tenants only; tenants managed by Panorama use a different API |
| Prisma SD-WAN | https://pan.dev/sdwan/docs/ | Unified and legacy APIs have different authentication |
| Prisma Access Insights | https://pan.dev/access/docs/insights/ | API version for the tenant; authentication and base URL differ from the common ones |
| Autonomous DEM | https://pan.dev/access/docs/adem/ | Region header |
| Prisma Browser | https://pan.dev/prisma-browser/ | Draft and publish steps, paging, limits |
| Prisma AIRS | https://pan.dev/prisma-airs/docs/home/ | Authentication and base URL of the specific AIRS API |
| PAN-OS XML and REST | https://pan.dev/panos/docs/ | Software version; links to the technical documentation |

## Token flow for Strata Cloud Manager and most SASE services

The published flow is OAuth 2.0 client credentials:

1. A service account in a tenant service group supplies the client ID and secret, and needs at least one role.
2. The token request names the tenant service group in its scope.
3. The token goes into the `Authorization` header of each call.

Read the current token URL, base URL and token lifetime at https://pan.dev/scm/docs/getstarted/ and https://pan.dev/sase/docs/access-tokens/. The SASE and Strata Cloud Manager pages show different API base URLs, so check that host and path come from the same reference.

Frequent mismatches to look for:

- The service account belongs to a different tenant service group from the one in the scope.
- The service account has no role, or its role does not cover the service.
- A region header is missing for a service that needs it, or sent to one that rejects it. See https://pan.dev/scm/docs/api-call/.
- For the unified Prisma SD-WAN API, the profile call described on the same page was not made after the token was obtained.
- Only the first page of a list was read.

## Candidate and running configuration

Cloud configuration changes go to a candidate first and take effect after a push, which runs as a job. Validate three things separately: the change calls, the push scope, and the job result. PAN-OS likewise separates candidate changes from commit, and Panorama adds a push to devices. A successful change call is not evidence that traffic is affected.

## PAN-OS

- Pick the XML or REST API on purpose; the vendor documentation describes the differences and what each covers.
- XML API: check request type, action, XPath and element for the exact version. Reading configuration, changing it, running operational commands, importing files, updating user mappings and committing are different request types with different risk. An operational command must be classed by what it does.
- REST API: the version in the path must match the device, and the location parameters must match the object's place. The device's own documentation at `/restapi-doc` is specific to its version.
- Another administrator's pending changes can be included in a commit. Check pending changes and commit scope before confirming one.
