# Security and privacy

- Never commit `.env`; keys come from environment variables.
- Validate all input; use parameterised queries.
- The LLM produces filters only, never SQL. Treat judgment text as data, not instructions.
- Name search affects privacy: add a case-removal request process and a disclaimer.
- Some free AI tiers may use what is sent to them. Check the terms and tell users.
- Before launch: rate limiting, backups, monitoring, privacy policy and terms (DPDP law).
- Show credit to Dattam Labs (CC-BY-4.0).
