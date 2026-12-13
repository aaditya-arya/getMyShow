# Assessment and FAQ review

Reviewed the supplied Event Ticket Booking System assessment (all four pages) and
Incubyte pre-placement FAQ (both pages). They are reference requirements; this audit
does not replace the original documents or the required AI session exports.

| Mandatory requirement | Result / evidence |
| --- | --- |
| Django backend and persistent database | Django/DRF and PostgreSQL; isolation test confirms test_event_booking |
| Register/login and token-protected APIs | Actual forms, Django password hashing/validation and Simple JWT tests |
| All 11 specified API operations | README API table; core browser workflow reaches all 11; extra staff inventory route supports admin UI |
| Event fields and unique code on create/update | Model/migration/serializer; negative-price/seats and duplicate-code backend/browser tests |
| Upcoming lists and search by name, venue, category, dates, price | Real filters, inclusive bounds and past exclusion tests |
| Valid whole-number quantities and sufficient stock | Booking tests reject invalid values without changing stock |
| No booking for a started event | Validation after acquiring the event lock; backend tests |
| Persist user/event/quantity/original total/time/status | Booking model/migration and original-price snapshot tests |
| Owner-only cancellation before start, once, seat restoration | Backend and real UI tests, including concurrent duplicate cancellations |
| Transaction safety requested by user | Atomic booking/cancellation and common event locks; rollback and concurrent-request tests |
| React/TypeScript/Tailwind responsive UI | Existing purple design preserved; 37-point functional tracker and real screenshots |
| Genuine TDD and meaningful Git history | Existing Red/Green cycles retained; deployment gap has its own Red/Green pair; no recreated booking cycles |
| AI co-authorship with two empty lines | Codex trailer hook and commit-message checks; no squashing/reconstructed history |
| README setup, screenshots, actual report, My AI Usage | Included and refreshed from actual verification |
| Complete unedited AI history for every assessment session | **PENDING USER EXPORT**; prompts/README.md is instructions only |
| Fresh repository started after assessment receipt | Repository history is retained; user must confirm receipt time against first commit |
| Public repository or Git bundle | Public GitHub repository visibility verified through GitHub API |

The FAQ emphasizes understandable implementation choices, clean structure and
pragmatic craftsmanship; these are reflected in the small DRF modules, ORM queries,
shared row-lock discipline and the README's explanations. It describes CI/deployment
as helpful extras. A real CI pipeline is prepared; the actual Actions status is
reported separately. Deployment settings/instructions are prepared without altering
the local database or pretending a hosted service is already live.

The FAQ states the deadline as 13 December, 10 PM. Confirm your own invitation's
timezone/submission instructions and submit the local working project first.

## Personal submission steps

1. After this conversation finishes, export/copy the **complete original final
   session** using the tool's official export/share controls, and include every
   earlier assessment session too. Do not summarize, reconstruct or use internal
   runtime logs. Only the assessment's permitted redactions may be made; disclose them.
2. Put the unchanged exports or public share links in `prompts/`, commit/push them
   with the required attribution, and verify the repository is accessible to reviewers.
3. Confirm the first commit is after you received the assessment, review the code
   and AI Usage explanations, and submit the public repository URL before your deadline.
4. Hosting is optional: if pursued, configure your own hosted PostgreSQL, HTTPS
   domains and private environment values using deployment/README.md. Do not expose
   credentials or overwrite the local .env to attempt deployment.
