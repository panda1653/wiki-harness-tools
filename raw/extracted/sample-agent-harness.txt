# Agent Harness Sample Note

A reusable agent harness should define clear rules, available tools, validation steps, and visible logs. The goal is to make an AI agent repeatable rather than merely conversational.

Key ideas:

- Raw sources should remain separate from generated wiki pages.
- Agents should access the wiki through bounded tools such as list, search, and get page.
- Hooks can run validation after ingest.
- Skills can package recurring maintenance behavior.
- A local viewer makes the knowledge base inspectable by humans.
