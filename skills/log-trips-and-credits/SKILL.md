---
name: log-trips-and-credits
description: Log a transfer or trip the traveler already made, link a transfer to the booking, check unused card credits, and update Flyga wallet records. Use when they say log, record, update balances, or ask whether they are missing card credits. Confirm before deletes. These tools edit the Flyga log only.
---

# Log trips, transfers, and card credits

Create, update, and delete tools only edit the member's Flyga log. They do not move points, book flights, charge a card, or spend money. Say that before you write.

Call only tools that `tools/list` returns. Never invent or rename a tool.

The member usually is not a points expert. Explain terms such as transfer, trip log, and credit window in plain language.

## Example questions

- I transferred 80,000 Bilt points to Alaska for this booking; log both and link the transfer to the trip.
- Log another 10k transfer from Bilt.
- Update my balances.
- Am I missing any card credits I'm paying for?

## Before any write

- Call `get_wallet` and consider the whole wallet, not just one bank.
- Resolve program names with `search_programs` or `get_program`.
- Read current state with `get_wallet`, `list_transfers`, `list_redemptions`, or `list_benefit_claims` so you edit the right row.
- Write only when they asked to log, record, update, or remove something. Advice questions stay on read tools.
- Confirm the program, amounts, and date. If they said "today" and gave no date, use today's date.

## Log a transfer they already made

`create_transfer` records a transfer in Flyga. Required: `fromProgramId`, `toProgramId`, `pointsCost`, `pointsReceived`, `transferDate` (`YYYY-MM-DD`).

- If a bonus applied, they can say so. If they omit `bonus`, Flyga uses the live promotion when there is one.
- Logging also starts tracking the source and destination programs at balance 0 when they were not tracked.
- Pass `decreaseBalanceId` only when they asked to subtract the points from a tracked wallet balance. That id comes from `get_wallet` and must match the source program. Omit it to leave balances unchanged.
- Afterward, say the row is in their Flyga Transfers list. The bank still has to move the points if they have not done that yet.

Use `list_transfers` / `get_transfer` to review. Use `update_transfer` only for fields they asked to change.

## Log a trip they already booked

`create_redemption` records a flight, hotel, or car rental. Required: `destinationProgramId`, `type` (`flight`, `hotel`, or `carRental`), `pointsRedeemed`, `redemptionDate`.

- For a flight, pass `originIataCode` and `destinationIataCode`, or a full `flightItinerary`. Resolve city names with `search_airports`.
- A round trip's destination is the outbound arrival (SFO to HND to SFO is SFO to HND).
- Use the ticket's actual cash price in `fareInfo` when they know it. That is what Flyga uses to judge the value of the miles. If they do not know the cash fare, log miles and airports first and edit later with `update_redemption`.
- Pass `decreaseBalanceId` only when they asked to subtract the miles from the matching wallet balance.

Use `list_redemptions` / `get_redemption` to review.

## Link a transfer to the trip

When they booked with miles that came from a transfer, log both and link them:

1. Log the trip with `create_redemption` and keep the returned trip id.
2. Log the transfer with `create_transfer`, and pass that trip id as `redemptionId`.
3. If the transfer is already logged, call `update_transfer` with `transferId` and `redemptionId`.

For "I transferred 80,000 Bilt points to Alaska for this booking; log both and link the transfer to the trip," do all three steps that apply. Do not leave the transfer and the trip unlinked when they asked to connect them.

## Card credits

A card credit is a statement credit or perk on a card they already hold, such as a hotel credit for this half of the year.

For "Am I missing any card credits I'm paying for?":

1. `get_wallet` for every card, including annual fees.
2. `list_benefit_claims` with `status: unused` and `windowYear` for this calendar year.
3. Say which unused credits sit on cards they pay for, and what each credit is worth when Flyga has the amount.

Then:

- Open one claim with `get_benefit_claim` when they want the terms.
- `update_benefit_claim` can mark a claim `used`, `hidden`, or `writtenOff`, or record `capturedCents`. Confirm the card, the credit name, and the window first.
- Chat cannot create a brand-new benefit claim. That stays on go.flyga.app.

## Wallet cards

If `search_card_products` is in `tools/list`:

- Find a catalog card with `search_card_products` (`query` at least 2 characters).
- `add_wallet_card` takes exactly one of `enrollmentProductId` or `slug`, plus optional nickname and dates.
- `update_wallet_card` changes only the fields you send. `userCardId` comes from `get_wallet`.
- `remove_wallet_card` removes the card and its benefit claims. It does not change the points balance.

If those tools are missing from `tools/list`, tell the member to add or remove the card on go.flyga.app.

## Update balances

For "Update my balances," read `get_wallet`, confirm each program and the new number, then call `set_wallet_balance`. That write overwrites the stored balance. It does not move points at the bank.

## Confirm before deletes and overwrites

Ask and wait for a yes before:

- `delete_transfer`
- `delete_redemption`
- `remove_wallet_card`
- `untrack_wallet_program`

Also confirm before `set_wallet_balance`, `update_transfer`, `update_redemption`, and `update_wallet_card` when the change overwrites a stored value. `untrack_wallet_program` stops tracking a program. It does not delete transfers or trips. `delete_transfer` does not untrack programs.

## Do not

- Do not say Flyga transferred points, booked travel, or paid a bill.
- Do not delete, untrack, or remove a card without a clear yes.
- Do not invent or rename tools.
