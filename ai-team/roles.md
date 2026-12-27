# A handoff that another person can reproduce

This is a reference workflow. Each name below describes a role, with no live connections to agents.

| Role | Input | Return |
|---|---|---|
| Coordinator | A request and scope | A ticket with one acceptance test and a list of forbidden side effects |
| Builder | The ticket and a clean copy | A patch, dependencies and a command that reproduces the result |
| Reviewer | Original request and patch | Independent evidence or a minimal failing example |
| Owner | Diff, review and rollback instructions | Explicit decision |

Give the reviewer the task and the diff before sharing the builder's rationale. For example, replay the same click event twice and try an empty event ID. Count only distinct nonempty IDs. If the test fails, return the case to the builder.

Store only the ticket ID and a short evidence summary in the board. Roles are labels supplied by the caller. The example provides no authentication or execution privileges.
