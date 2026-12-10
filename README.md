# Labadabaw POS — Laundry Tracker

A web app for daily laundry shop operations: job orders, payments, accounts receivable, deliveries, customers and daily closing reports. The whole app is one file, `index.html`.

**Live app:** https://claude.ai/artifact/JLGZL8cczWVGL3hhLMi3kU (claude.ai sign-in required; the owner shares access from the Share menu)

## Features

- **Job Orders home.** After signing in, staff land on a screen with a big green **Add Laundry** button and today's laundry as cards. Each card has one-tap **Mark paid** and **Mark delivered** buttons. Filters: Today's laundry, Waiting for pickup, Unpaid, Delivered today.
- **Add Laundry.** Staff type the laundry number from the paper slip (numbers and letters, leading zeros kept, e.g. `0088`). The app warns about duplicates and blocks them. It also suggests the next number, which staff can change.
  - Loads × price per load (default ₱200)
  - Optional additional dryer (default ₱50) and other add-on services
  - Products such as detergent and fabcon, with quantity × unit price. Staff can add a new product to the list right from the form; only the owner changes prices later.
  - Walk-in or regular customer, optional contact number and optional address
  - Pay in full, pay part, or pay on pickup
- **Payments.** Each payment is a separate record: Cash, GCash, Maya, Bank Transfer or Other, with an optional reference number. Payments are never overwritten. The owner can void one with a reason, and the record is kept.
- **Accounts receivable.** Every order with a balance, how many days it has been outstanding, and a filter for one customer. Each order is paid separately.
- **Customers.** Customer list with an optional address, plus order history, total spending and outstanding balance.
- **Reports and daily closing.** Daily, weekly and monthly reports. Charges count by order date; collections count by payment date. Totals by payment method. A daily closing saves a fixed snapshot of the day. Exports to CSV (opens in Excel; leading zeros kept), plus a printable report.
- **Receipts.** A thermal-style receipt (80 mm) that downloads ready to print, or that staff can copy as text for SMS or chat.
- **Owner controls (PIN).** Prices, products, services, staff, business info, staff PIN, editing orders, changing laundry numbers, voiding, re-closing a day, backups and the audit log.
- **Audit log.** Every financial change is logged with the staff member, the time, and the values before and after.

## How data is stored

No Firebase or other external database is needed. When the app runs as a claude.ai artifact, it uses the artifact's built-in shared database. Every signed-in device sees the same records live.

- Staff need a claude.ai sign-in with **Contributor** (or higher) access to the artifact so they can record orders. View-only access can read records but not change them.
- The database holds about 25,000 records in total (orders, payments, customers and logs). That is roughly a year at 30 orders a day. Download a backup monthly from **Settings → Database**.
- Two staff saving the same laundry number at the same moment can't both succeed: the app briefly locks the number while it saves.

**Opening `index.html` outside claude.ai** (straight from disk or from another host) runs it in **local mode**. Data is then saved only in that browser's local storage and isn't shared between devices. This is useful for trying the app or running the tests, not for running the shop. To run it on your own hosting with shared data, the small storage layer (`class Cloud` in `index.html`) would need to be swapped for another backend, such as Firebase Firestore or Supabase.

## First-time setup

1. Open the app. A setup screen asks for the business name, address, contact number, price per load, dryer price, staff names, an owner PIN (4–8 digits) and, optionally, detergent and fabcon prices.
2. Each staff member picks their name on the sign-in screen. The owner can add a shared staff PIN in Settings.
3. Owner-only screens ask for the owner PIN. Owner mode locks itself after 10 minutes.

Security note: the PINs protect against changes inside the app. They are not strong security. Anyone with edit access to the artifact and technical skill could write to the database directly, so share the app only with people you trust.

## Updating the live app

The live app is published from `index.html`. After changing the file, republish it to the same artifact (ask Claude to publish the new version). Data in the database is kept across versions.

## Tests

Browser tests in `tests/` use [Playwright](https://playwright.dev/python/). They run the app in local mode:

```bash
pip install playwright
python -m playwright install chromium        # or set CHROME=/path/to/chrome
python tests/test_smoke.py                   # pricing, duplicates, payments, price change, renumbering, audit
python tests/test_payments_next_day.py       # next-day payment counts in that day's collections; two orders stay separate
python tests/test_job_orders.py              # Job Orders: mark paid (GCash), mark delivered, collect-then-deliver
python tests/test_new_product.py             # add a new product from Add Laundry, duplicate names reuse the existing one
python tests/test_address.py                 # optional customer address, auto-fill, receipt
```

The owner can also run the pricing checks from inside the app: **Settings → Database → Run calculation checks**. They cover ₱600, ₱650 and ₱705 totals, the ₱205 balance, status changes, and laundry number handling.

Payment and delivery logic is in `index.html` under `calcOrder`, `payState`, `recordPayment`, `quickPay` and `setDelivered`.
