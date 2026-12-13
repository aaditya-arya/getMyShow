# Frontend verification tracker — 37/37

The 37 requested behaviours are implemented and exercised by the verification
below. This is a local functional checklist, not a claim of production load testing
or support for every browser. Edge is used locally; CI uses Chromium.

Evidence files:

- **Core browser:** `backend/browser_tests/test_application.py` runs the production
  build with real registration/login, all 11 required endpoints, admin operations,
  booking/cancellation, expired JWT and desktop/mobile screenshots.
- **Checklist browser:** `backend/browser_tests/test_frontend_checklist.py` verifies
  individual/combined filters, inventory and original-price history, privacy,
  duplicate-code errors, mobile admin layout, logout and network failure recovery.
- **Component:** `frontend/src/BookingApp.test.tsx`, `TimeBoundary.test.tsx`,
  `api.test.ts`; existing visual-prototype tests are preserved too.
- **Backend:** registration/login/events/booking/cancellation/permission tests in
  `backend/tests`, including independent-connection PostgreSQL concurrency checks.

| # | Requested behaviour | Verified evidence |
| ---: | --- | --- |
| 1 | Registration with four fields | Core browser registration and component registration |
| 2 | Email/password login | Core browser actual login, backend login contracts |
| 3 | Backend validation errors displayed | Real incorrect login, reversed range and duplicate-code errors |
| 4 | Logout | Checklist browser verifies cleared session and public navigation |
| 5 | Expired JWT handling | Core browser signed expired token and component 401 test |
| 6 | Customer/admin navigation | Both real browser flows; staff-only buttons absent for customer |
| 7 | Fetch real upcoming events | Real GET /api/events; past record excluded |
| 8 | Name, venue, category, date, price, seats | Real rendered cards and core screenshots |
| 9 | Search name and venue | Checklist browser, separate real requests |
| 10 | Category filter | Checklist browser real Conference result |
| 11 | Date range | Checklist browser local calendar boundaries; backend date tests |
| 12 | Price range | Checklist browser real price results and combined bounds |
| 13 | Loading, empty, error states | Real request held then continued; empty DB; aborted connection then real retry |
| 14 | Select ticket quantity | Both browser flows choose two tickets |
| 15 | Calculated total | Checklist browser asserts ₹1,998 before confirmation |
| 16 | Actual booking API | Browser POST /api/events/id/book and PostgreSQL assertions |
| 17 | Disable sold-out/started booking | Core browser sold-out; clock-boundary component test for event starting |
| 18 | Update available seats | Browser rendered card shows decreased stock and database is checked |
| 19 | Confirmation and booking errors | Core success; checklist real competing booking causes insufficient-stock error |
| 20 | Only own bookings | Checklist seeds another user's real booking, UI shows one owned record; backend scope tests |
| 21 | Original price and quantity | Checklist reprices event after booking; displayed original total stays ₹1,998 |
| 22 | Confirmed/cancelled status | Browser status labels and retained database record |
| 23 | Eligible cancellation | Real owner cancellation before future event; backend rejects started event |
| 24 | Refresh inventory after cancellation | Checklist returns to Discover and verifies restored seat count |
| 25 | Prevent repeat cancellation | Browser removes cancel button; backend rejects repeated/concurrent cancellation |
| 26 | Create events | Core browser form + real POST |
| 27 | Edit events | Core browser form + real PUT |
| 28 | Delete events | Core browser deletes unbooked event; booked history rejects deletion |
| 29 | Add seats | Core browser form changes 100 available to 150 |
| 30 | Duplicate-code errors | Checklist actual create and update errors, existing records preserved |
| 31 | Frontend/backend admin restrictions | Role navigation and backend customer/anonymous permission tests |
| 32 | Responsive desktop/mobile | 1440px and 390px browser captures; discovery/admin overflow assertions |
| 33 | Purple getMyShow branding | Actual captured registration, discovery, booking and admin screens inspected |
| 34 | No runtime mock data | Production pages call typed fetch API; browser data comes from PostgreSQL |
| 35 | No broken controls/links in required flows | Core/checklist navigation, forms and modal controls; no uncaught core browser errors |
| 36 | Production build passes | Actual final frontend-typecheck/build command output |
| 37 | No exposed credentials | Local .env ignored/untracked; production variables private; only public API origin is VITE-prefixed |

Unit-test fetch mocks are isolated to tests. Browser fixture records are genuine
disposable PostgreSQL rows; no fixture inventory is shipped as application data.
The loading/error browser check delays/aborts transport without substituting
successful API responses. Generated stage art is promotional imagery, not fake stock.

Actual final results and any failures are in [the automated report](../reports/final/test-report.md).
