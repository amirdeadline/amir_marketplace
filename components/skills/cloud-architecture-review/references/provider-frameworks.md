# Provider frameworks

Start from the live page each time. Providers rename, add and reorder pillars; the names below are only a starting point, last checked in December 2026.

| Provider | Framework | Start page |
| --- | --- | --- |
| AWS | AWS Well-Architected Framework | https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html |
| Azure | Azure Well-Architected Framework | https://learn.microsoft.com/en-us/azure/well-architected/pillars |
| Google Cloud | Google Cloud Well-Architected Framework | https://docs.cloud.google.com/architecture/framework |

## Pillars

| Topic | AWS | Azure | Google Cloud |
| --- | --- | --- | --- |
| Operations | Operational excellence | Operational Excellence | Operational excellence |
| Security | Security | Security | Security, privacy, and compliance |
| Reliability | Reliability | Reliability | Reliability |
| Performance | Performance efficiency | Performance Efficiency | Performance optimization |
| Cost | Cost optimization | Cost Optimization | Cost optimization |
| Sustainability | Sustainability | Not a separate pillar | Sustainability |

The providers also publish extra guidance for workload types such as AI, analytics or regulated industries. Look for one that matches the workload before reviewing.

## Where to check facts

- Limits and quotas: the service's own quota page, for the region in use. Many quotas can be raised on request; note whether the figure is a default or a hard limit.
- Availability commitments: the provider's service level agreement for that service. Read the conditions, because the commitment often needs a certain redundancy setting.
- Prices: the provider's pricing page or calculator, with region, date and assumptions noted. Discounts and commitments differ for each customer.
- Service availability: the provider's list of products by region.

## Questions that often find something

- Which single component, credential or person stops the whole service?
- Is a "multi-zone" service really configured across zones, including its database and its outbound path?
- When was a restore last tested, and how long did it take?
- What does one unit of traffic cost, and what happens to the bill at ten times the load?
- Who is told when the budget is exceeded, and what can they do about it?
