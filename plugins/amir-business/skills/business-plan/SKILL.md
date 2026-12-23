---
name: business-plan
description: Create or update a business and operating plan with a service catalogue, pricing assumptions, cost structure, milestones and risk register. Use when asked to plan a business, define services and prices, estimate running costs or break-even, or turn a validated idea into an operating plan.
---

# Business plan

Produce a plan whose numbers can be traced to a stated basis and changed when the basis changes.

## When to use

- The user asks for a business plan, service catalogue, pricing model, cost structure or break-even estimate.
- A validated idea needs milestones, owners and operating steps.
- An existing plan needs updating with actual results.

## When not to use

- It is not yet clear that anybody wants the offer: use `business-validation` first.
- The work is one customer engagement: use `scope-and-sow`.
- The work is a software or infrastructure delivery plan: use `implementation-plan`.
- The user needs statutory accounts, tax treatment or investment advice: refer to a qualified professional.

## Inputs

- The offer, the target customer and the region and currency.
- Capacity: who does the work and how many hours per week they have.
- Known costs, quotes, past sales and any existing plan or validation result.
- The planning period. Default: twelve months, reviewed quarterly.

Ask in one message for missing offer, customer, capacity or currency. Use the defaults above for the rest and say so.

## Procedure

1. Read the existing material and list what is documented (with the file or source) and what is assumed.
2. Write the service catalogue. For each service: customer problem, what is delivered, what is excluded, delivery effort in hours, prerequisites, and how completion is recognised. Start with one to four services.
3. Build an assumption register before any calculation. Each row: id, figure, value or range, basis, confidence, and how and when it will be checked. Every financial figure is an entry here, including prices and costs the user supplied; the basis then reads "user statement" or names the quote.
4. Set pricing per service. State the pricing model (hourly, fixed, retainer, subscription) and why it fits. Compare against delivery cost and against sourced alternatives. Show low, expected and high cases.
5. Set out the cost structure: fixed costs per month, variable cost per sale, one-off set-up costs. Include the owner's unpaid time as a separate line so that it is visible. List tax, insurance and licensing as topics to confirm, not as values, unless a source is supplied.
6. Calculate revenue, contribution and break-even from the register. Show each formula in words with assumption ids. Run the calculation with a script or spreadsheet rather than by estimation, and check the expected delivery hours against the stated capacity.
7. Define milestones. Each has a date or a trigger, an observable result, an owner and the decision it unlocks. The first one must produce customer evidence.
8. Write the operating rhythm: how leads, delivery, invoicing, support and review happen, who does each and with which record.
9. Create the risk register: risk, likelihood, impact, early signal, response, owner. Keep the ten that matter most and include loss of the largest customer and absence of the main person when they apply.
10. List the three assumptions with the greatest effect on the result, and the action that checks each.

Write the plan to a file in the project after stating the path. Update an existing plan in place and keep its assumption ids stable.

## Validation

- Every financial figure is labelled "assumption" and has a basis. Search the output for currency symbols and check each one.
- Totals are recalculated from the register by running code; they match the text.
- Planned hours do not exceed capacity, or the gap is stated with its consequence.
- Facts and assumptions are in separate columns or sections.
- No milestone is an activity only ("work on marketing"); each has an observable result.

## If something fails

- A price or cost has no basis: leave it as "to be confirmed" and show how the result depends on it. Do not insert a typical value from memory.
- The plan does not break even in any case: report that first and show which assumption would have to change and by how much.
- Actual results contradict the plan: update the register, keep the old value in the change note and recalculate.

## Done when

The user has a catalogue, an assumption register, recalculated financials, milestones, an operating rhythm and a risk register, plus the three assumptions to check next.
