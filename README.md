# Flyga

<p align="center">
  <img src="assets/logo.png" alt="Flyga logo" width="96" height="96">
</p>

[Flyga](https://flyga.app) is a points and miles app. It keeps your loyalty programs, balances, and cards in one wallet, tracks live transfer bonuses, estimates what a point is worth, and helps you decide which points to move for a trip.

This plugin connects [Cursor](https://cursor.com) and [Grok Bot](https://grok.com) to Flyga through Flyga's official remote [Model Context Protocol](https://modelcontextprotocol.io/) server. Once connected, your assistant can answer points questions from your real wallet instead of guessing.

## What the plugin does

- Reads your wallet: tracked programs, balances, and cards.
- Checks live transfer bonuses and Flyga's published value of a point.
- Ranks which points to transfer, and how many, to reach a miles goal, using your whole wallet.
- Compares a ticket's cash price with its miles price.
- Logs transfers and flight, hotel, or car trips you already made, and links a transfer to the booking it paid for.
- Shows unused card credits and lets you mark one used, hidden, or written off.
- Searches programs, airports, airlines, and lounges.

Logging a transfer or trip only updates your Flyga records. It does not move points, book travel, or spend money. You still transfer at the bank and book with the airline or hotel.

## Requirements

- A Flyga account at [go.flyga.app](https://go.flyga.app).
- Cursor or Grok Bot with plugin support.

## Install

### Cursor

1. Open **Cursor Settings → Plugins**.
2. Search for **Flyga**.
3. Click **Install**, then complete the Flyga sign-in prompt and click **Allow**.

Or run `/add-plugin flyga` in chat.

### Grok Bot

1. Open **Settings → Plugins**.
2. Install **Flyga**.
3. Complete the same Flyga sign-in and click **Allow**.

After you connect, try asking: "What should I do with these points?"

To disconnect later, open [go.flyga.app](https://go.flyga.app) and go to **Account → Connected apps**.

## Sign-in

Sign-in uses OAuth. Cursor or Grok Bot opens Flyga's sign-in page for `https://api.flyga.app/mcp`. Sign in with an email code or passkey, then click **Allow**. This repository contains no API key, client secret, or token.

The plugin only ships the server URL:

```json
{
  "mcpServers": {
    "flyga": {
      "type": "http",
      "url": "https://api.flyga.app/mcp",
      "placement": "server"
    }
  }
}
```

## Features

| Area | What it covers |
| --- | --- |
| Wallet | See tracked programs, balances, and cards. Start or stop tracking a program, update a balance, and add or update a card. |
| Bonuses and value | See live transfer bonuses, which programs a bank currency can transfer to, and Flyga's published value of a point. |
| Transfer options | Rank which points to transfer, and how many, to reach a miles goal. Advice uses your whole wallet, not just one bank. |
| Cash vs miles | Compare a ticket's actual cash price with the miles price. |
| Transfers and trips | List and log transfers and flight, hotel, or car trips you already made. A transfer logged for a booking can be linked to that trip. |
| Card credits | See unused card credits and mark one used, hidden, or written off. Creating a new credit record stays on the website. |
| Catalog | Search programs, airports, airlines, and lounges. |
| Feedback | Report a missing partnership or a wrong valuation. |

The connected server decides which tools are available. The assistant uses only the tools that server lists.

## Skills

| Skill | What it does |
| --- | --- |
| [`help-with-points`](skills/help-with-points/SKILL.md) | Answers everyday questions about balances, cash vs miles, live bonuses, and which points to move. Explains points terms in plain language. |
| [`log-trips-and-credits`](skills/log-trips-and-credits/SKILL.md) | Logs a transfer or trip you already made, links a transfer to the booking, checks unused card credits, and confirms before deletes. |

## Example prompts

- What should I do with these points?
- Is a $300 United fare better or worse than 20k miles?
- I have about 10k Chase points and 150k Bilt; what's the cheapest way to top up United?
- Are there any transfer bonuses to United right now?
- Am I missing any card credits I'm paying for?
- Update my balances.
- I transferred 80,000 Bilt points to Alaska for this booking; log both and link the transfer to the trip.
- Log another 10k transfer from Bilt.

More prompts: [flyga.app/docs/mcp/03-what-to-ask](https://flyga.app/docs/mcp/03-what-to-ask/).

## Good to know

- Flyga ranks transfer options. It does not move points at Chase, Amex, Citi, Bilt, or an airline.
- The assistant confirms before deleting a logged transfer or trip, removing a card, or stopping tracking a program.
- The Points + Cash Calculator stays on [go.flyga.app](https://go.flyga.app).

## Repository layout

```
.cursor-plugin/plugin.json   Plugin manifest
mcp.json                     Flyga MCP server URL
skills/                      Skills bundled with the plugin
assets/                      Logo
.github/                     Package checks that run on every pull request
```

## Support and security

- Help and feedback: [flyga.app/support](https://flyga.app/support/)
- Bugs in this plugin: open an issue in this repository.
- Security reports: see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © Flyga Labs, Inc.

[Website](https://flyga.app) · [Privacy](https://flyga.app/privacy/) · [Terms](https://flyga.app/terms/)
