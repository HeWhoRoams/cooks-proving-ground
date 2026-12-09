# 0002: Structured Quantity Tokenization and Cook State Persistence

To deliver reliable real-time serving scaling where instruction steps always display accurate inline ingredient amounts, procedural text is parsed by the backend into structured Quantity Tokens rather than modified via raw browser regex replacement. This strictly prevents non-measurement numbers (such as cooking durations, oven temperatures, or step numbering) from being erroneously scaled.

The client application tracks Cook State—including active serving count, completed checklist items, active step pointer, and timer states—exclusively in browser `localStorage` and engages the HTML5 Screen Wake Lock API during Cook Mode to ensure uninterrupted kitchen execution without requiring server-side user accounts or database sessions.
