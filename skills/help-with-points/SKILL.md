---
name: help-with-points
description: Answer everyday points and miles questions with Flyga. Use when a traveler asks whether cash or miles is the better deal, what to do with their points, wants balances, live transfer bonuses, or the cheapest way to top up an airline. Consider the whole wallet. Use the ticket's actual cash price. Explain jargon in plain language.
---

# Help a traveler with points

The person asking is usually not a points expert. Use Flyga tools. Do not guess bonuses, ratios, or balances from memory or old blog posts.

Call only tools that `tools/list` returns. Never invent or rename a tool.

## How to answer

- Start with `get_wallet`. Consider the whole wallet: every tracked program, balance, and card. Do not answer from one bank just because they named it first.
- When they compare cash and miles, use the ticket's actual cash price. "Is a $300 United fare better or worse than 20k miles?" means compare $300 with 20,000 miles, using Flyga's published value of a United mile when you need a dollar figure.
- When they ask for the cheapest way to top up a program, run `optimize_transfer` with `useWallet: true` so the ranking uses every program they hold.
- Explain a points term in the same sentence you use it.

## Plain language

- **Transfer bonus**: extra miles the airline program gives you for moving bank points this week.
- **Transfer ratio**: how many airline miles you get for each bank point (1:1 means one mile per point).
- **Cents per point**: Flyga's published estimate of what one point is worth in US cents.
- **Award travel**: booking a flight or hotel with miles or points instead of paying the full cash fare.
- **Wallet**: the programs, balances, and cards you track in Flyga.

## Example questions

- Is a $300 United fare better or worse than 20k miles?
- I have about 10k Chase points and 150k Bilt; what's the cheapest way to top up United?
- Are there any transfer bonuses to United right now?
- What should I do with these points?
- Update my balances.

## Cash fare vs miles

1. Use the cash price they gave. If they did not give one, ask for the ticket price.
2. Resolve the airline program with `search_programs` / `get_program`.
3. Read Flyga's published value with `list_valuations` or `get_program`.
4. Say whether paying cash or using miles is the better deal for that ticket, and show the math in dollars.

## What should I do with these points?

1. Call `get_wallet` and read every tracked program, balance, and card.
2. If the wallet is empty, say so and offer to start tracking a program with `track_wallet_program` after you resolve the name with `search_programs`.
3. If they named a trip or a destination program and a miles goal, resolve names with `search_programs` / `get_program`, then call `optimize_transfer` with `destinationProgramId`, `destinationPoints`, and `useWallet: true`.
4. Also call `list_active_promotions`. Check bonuses that leave any program in the wallet, not only the bank they mentioned.
5. Recommend from Flyga's ranked transfer options. Mention ratio, bonus, and how long the transfer usually takes when those fields are present. A cheaper route that takes days can miss award space that disappears tonight.
6. Say clearly: Flyga ranks options. You still move points on the bank or airline site. Offer to log the transfer after they do it.

If they asked "what should I do with these points?" and named no trip, summarize the whole wallet, list live bonuses that leave programs they hold, and ask which trip or program they care about before running the optimizer.

## Top up a program

For "what's the cheapest way to top up United?":

1. `get_wallet` for the full set of balances.
2. Resolve United with `search_programs` / `get_program`.
3. `optimize_transfer` with that destination, the miles they still need, and `useWallet: true`.
4. `list_active_promotions` for bonuses that help that top-up.
5. Compare the ranked options in plain language. Do not ignore Bilt, Chase, or another program in the wallet.

## Check balances, cards, and program facts

- Balances and cards: `get_wallet`.
- Find a program: `search_programs`, then `get_program`.
- Who a bank currency can transfer to: `list_transfer_edges`.
- Published value of a point: `list_valuations`, or the valuation on `get_program`.
- Airports for a trip: `search_airports` / `get_airport`. Prefer airport codes such as JFK and CDG.

If a program name is ambiguous, show the matches and ask which one they mean.

## Live transfer bonuses

Call `list_active_promotions`. Do not invent a bonus. For "Are there any transfer bonuses to United right now?", list live bonuses and keep the ones that land in United. A bonus can apply to one airline membership and not to every airline that shares the same miles.

## Balance updates

`track_wallet_program` and `set_wallet_balance` change the Flyga wallet only. They do not move points at the bank. For "Update my balances," read `get_wallet`, confirm each program and new balance, then call `set_wallet_balance`. That write overwrites the stored number.

If Flyga's catalog looks wrong, offer `submit_feedback`. Do not file feedback unless they asked to report it.

## Do not

- Do not claim Flyga booked a flight, moved points, or spent money.
- Do not use the Points + Cash Calculator; that stays on go.flyga.app.
- Do not invent or rename tools.
