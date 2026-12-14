# Labadabaw POS — Laundry Tracker

A web app for daily laundry shop operations: job orders, payments, accounts receivable, deliveries, customers and daily closing reports. The whole app is one file, `index.html`.

**Run it:** host `index.html` (see Firebase setup below), or use the claude.ai version: https://claude.ai/artifact/JLGZL8cczWVGL3hhLMi3kU

## Features

### Who sees what

After signing in, each person picks their name on the **"Who's working?"** screen. The **Owner** button there asks for the **owner PIN**.

| | Staff | Owner |
|---|---|---|
| Menu | Job Orders, Customers, Products | Dashboard, Reports; **Job orders** group (Job orders, Unpaid, Payments, All records); **Manage shop** (Products & stock, Customers); **Settings** (Settings, Audit log) |
| Job orders | Add laundry, mark paid, mark delivered | Also edit and remove |
| Customers | View the list and history | Add and edit |
| Products | View prices and stock | Add and edit products and prices, set stock, **+ Stock** when deliveries arrive |
| Dashboard and Reports | — | Yes |

Owner access lasts 12 hours, or until **Owner → Leave owner access**. If staff tap an owner-only action (e.g. Edit on a job order), the app asks for the owner PIN for that one action.

- **Past job orders (owner).** When the owner opens Add Laundry, a **Date received** section appears (date and time). Picking an earlier date enters an old job order from the paper records. It counts in the reports for that day. Tick **Already picked up** (on by default) and **Already paid in full** (with the method, dated that day) so it doesn't show up in today's work. The owner's **Mark paid** screen also has a **Paid on** date. Past entries are marked in the audit log. If that day was already closed, its report notes that the figures changed after closing.
- **Add / edit previous job orders (owner, Settings).** Pick a day, then type one job order per row: **laundry number**, **customer name**, **loads** and **amount paid**. The day's saved orders show as editable rows, with blank rows (and an Add row button) for new ones. New rows are charged today's price per load; saved orders keep their own price. Paying less than the total leaves the rest unpaid. Lowering an amount paid voids the old payment and records the new amount; raising it records the difference. Numbers used on another day are refused. Customers are matched by name or added. Payments are dated on that day, using the method you pick. Each change goes into the audit log.
- **Reports (owner), simplified.** Switch between Daily, Weekly and Monthly, with ‹ › to step back and forward. Total sales comes first, with Paid, Unpaid, Loads and Job orders under it. Below that, every sale is listed with the customer, loads, dryer and products, the amount, and whether it's paid, partly paid or unpaid. Weekly and monthly lists are grouped per day, with each day's totals. Charges breakdown, money collected by payment date, products sold, CSV exports and the printable report are under "More details". The daily closing stays on the Daily view.
- **Reports: cash and date ranges.** Each report shows **Cash received** (by the day the payment was made, older job orders included), then MariBank, BPI and all money received, and how much cash each staff member took in. **Dates** picks any range (e.g. Dec 9 – Dec 14), with Last 7 / 14 / 30 days shortcuts, grouped per day.
- **Laundry detergent tracker (Reports and Dashboard).** Each gallon washes about 34 loads. Every washed load counts, villa and house loads included (extra dryer runs don't). The card shows a bottle gauge per gallon, the gallon in use, loads and gallons on hand, average loads a day (last 14 days) and when it will run out. **Add new gallon** (several at once; empty ones are dropped) and **Correct count** (loads left in the open gallon + unopened gallons). Every report shows the gallons used in its period, e.g. "Detergent used this week: 3.2 gallons".
- **Hidden summary for Siri (Firebase only).** The app keeps one record, `summary/main`, for Apple Shortcuts / Siri. It's never shown in the app. It holds `date`, `loads` (today), `totalSales` (today), `cashOnHand` (cash received today), `totalUnpaid` (all job orders unpaid now), `detergentGallonsLeft`, `gasTankPercentLeft`, one ready-to-read sentence in `speech`, and `updatedAt`. A `yesterday` section has `date`, `loads`, `totalSales`, `cashOnHand`, `unpaid` (still owed on yesterday's job orders) and its own `speech`. Any shop device updates it a few seconds after a change (at most once a minute, only when a figure changed), at start, and right away at CLOSE SHOP or a gas/detergent change. It's never written while data is still loading or refused. The Firestore rules let the shop accounts write it; the read-only account `siri@labadabaw-pos.firebaseapp.com` can read it and nothing else.
- **Mark as unpaid (owner).** In a job order's details (e.g. Customers → customer → tap a past job order), **Mark as unpaid** voids its payments with a reason. The payment records are kept, marked voided, and stop counting toward collections. The order shows its full amount as unpaid again.
- **Removing a job order frees its number.** The removed order stays in records and the audit log, marked Removed, and its laundry number can be used again. No other order is renumbered.
- **Laundry records grouped by day.** Each day has a header row with its job orders, loads, sales, paid and unpaid totals.
- **CLOSE SHOP.** The person button (top right) opens today's loads, sales, collected and unpaid totals, with a big red **CLOSE SHOP** button. It saves the day's fixed snapshot (the daily closing the owner sees in Reports), then returns to "Who's working?". Closing again later the same day updates the snapshot with the newest figures. **Switch user only** changes the person without closing.
- **Dashboard (owner).** Today and this week (Mon–Sun) at a glance: loads, sales, collected and unpaid. Also a day-by-day bar for the week, everything unpaid right now, and low-stock warnings. Pick any date to look back.
- **Villa Laundry / House Laundry** (top bar, staff and owner). Each opens a box for the number of loads from the villa or the house. These loads are free: they don't count as sales or appear in money totals. They count only toward the gas tanks. The box lists today's entries; the owner can remove a mistaken one. Reports show them as "Villa/House loads (no charge)".
- **Gas tanks (owner dashboard).** Up to **2 tanks**, each lasting **220 loads/dryer runs** (each load and each extra dryer run counts as one). Villa and House loads count too. Each tank is drawn with its gas level as the gauge (blue → amber at 25% → red at 10%). Tank 1 is used first, then tank 2. The card shows only the date each tank was installed, the average use per day and the expected run-out date. **Add new gas tank** adds the first or second tank, or replaces an empty one (it's off while 2 tanks still have gas). Every tank counts as 220 automatically. **Settings → Gas tanks → Edit gas tanks** sets when tank 1 was installed, "Already used" (uses never entered in the app), or removes tank 2, and lists earlier tanks. Removed orders don't count.
- **Reports (owner).** Daily, weekly or monthly:
  - laundry charges by type and payments by method
  - payments for this period's orders vs. earlier orders
  - receivables
  - **what was sold** (loads, dryer runs, each product: quantity and sales)
  - **by staff** (orders, loads, sales, collected)
  - **top customers**
  - day by day
  - a full **job orders list**

  Exports to CSV, prints a report, and records the daily closing.
- **Stock.** Each product can have a stock count. It goes down automatically when a job order uses the product. It goes back up if the order is removed, or edited to use less. Low stock (5 or fewer by default; set per product) shows on the dashboard and on the product buttons.
- **Job Orders home.** A big green **Add Laundry** button, then tiles for **Loads today**, Waiting for pickup, Unpaid and Delivered today. Each order is a card with **Mark paid** and **Mark delivered**, plus **Edit**, **Receipt** and **Remove** links.
- **Add Laundry, kept short.** It asks for:
  - the laundry number, typed from the paper slip (letters allowed, leading zeros kept, duplicates blocked, next number suggested)
  - the customer, picked from a **dropdown of saved customers** or typed as a new name (saved automatically for next time; leave it blank for a walk-in)
  - the number of loads and the **number of dryer runs** (× ₱50 each)
  - products, added by tapping quick buttons

  There is no payment, contact or address on this form. The total and the **Save** button stay at the bottom of the screen.
- **Payments happen on the job order card.** **Mark paid** takes the full balance (Cash, MariBank in light orange, or BPI in light red; MariBank and BPI take an optional reference number). "Customer paying only part?" records a partial amount. Each payment is its own record. Payments are never overwritten or deleted, only cancelled with a reason.
- **Edit / Remove job orders (owner).** Edit changes the name, loads, dryer runs, products and note, and links to changing the laundry number. Remove takes the order out of the job orders, receivables and totals, and cancels its payments. It stays in All Records as *Removed*, with the reason in the audit log.
- **Products & stock.** Lists products and add-ons (dryer, and others such as folding) with prices and stock. New prices apply to new job orders only.
- **Side menu** starts collapsed to icons. ☰ expands it, and the setting is remembered. On phones, staff get a bottom bar (Orders, Add, Customers, Products); the owner gets Dashboard, Reports and More (the grouped menu).
- **Works offline** (hosted Firebase version). With no internet, staff keep adding orders, taking payments and marking deliveries. A banner shows how many changes are waiting, and everything uploads automatically when the connection is back. The app also *opens* without internet once it has been opened online on that device.
- **Accounts receivable, customers (with an optional address), reports and daily closing, CSV export, thermal receipts, audit log**: as before.

## Where the data is stored

`index.html` picks its database automatically:

| Where it's opened | Database | Who can use it |
|---|---|---|
| Your own website (GitHub Pages, Firebase Hosting, etc.) | **Firebase** (Firestore), project `labadabaw-pos` | Anyone who signs in with an allowed email + password |
| claude.ai artifact link | claude.ai's built-in database | claude.ai accounts the artifact is shared with |
| `index.html?mode=local` | This browser only (for trying it out and tests) | One device |

The two online databases are **separate**: orders entered on the claude.ai link do not appear in the Firebase version, and the reverse. Pick one for the shop. For a standalone app, use Firebase.

## Firebase setup (one time, about 15 minutes, free)

The Firebase config is already in `index.html` (`FIREBASE_CONFIG`). These values are public by design. Access is protected by sign-in and by `firestore.rules`.

1. **Turn on sign-in.** In the Firebase console, open **Build → Authentication → Get started → Sign-in method** and enable **Email/Password**.
2. **Create the accounts.** In **Authentication → Users → Add user**, create:
   - the **owner** account (e.g. your own email), and
   - the **shop** account. Staff sign in with username **Labadabaw** and the shop's short password. In Firebase, create it as:
     - Email: `labadabaw@labadabaw-pos.firebaseapp.com`
     - Password: the shop's short password followed by `#labadabaw`

     (Firebase needs an email and at least 6 characters, so the app turns the username into that email and adds `#labadabaw` to the password. These are set by `SHOP_USER`, `SHOP_DOMAIN` and `PASS_SUFFIX` in `index.html`. Keep the actual password out of this repository.)
3. **Create the database.** In **Build → Firestore Database → Create database**, choose a location near you (e.g. `asia-southeast1`, Singapore) and start in **production mode**.
4. **Publish the security rules.** Open `firestore.rules` and replace `owner@example.com` with the owner's email (lowercase), so that account can open the shop too. Paste the whole file into **Firestore Database → Rules** and click **Publish**.
5. **Host the app.** Either option works.
   - **GitHub Pages:** in this repo open **Settings → Pages**, set Source to **Deploy from a branch**, branch **main**, folder **/ (root)**, and save. The app will be at `https://aenexyz.github.io/Labadabaw-POS/`. (A free GitHub account can only publish Pages from a public repository.)
   - **Firebase Hosting:** `npm i -g firebase-tools`, then `firebase login`, then `firebase deploy --only hosting,firestore:rules --project labadabaw-pos` from this folder. You get `https://labadabaw-pos.web.app`.
6. **Allow the web address.** In **Authentication → Settings → Authorized domains**, add `aenexyz.github.io` if you used GitHub Pages. Firebase Hosting domains are already allowed.
7. **Set up the shop.** Open the app, type the **owner email** as the username, and enter the owner password. Fill in the setup screen: business name, prices and staff names. The shop account is already filled in.
8. On each counter device, sign in once with username **Labadabaw** and the shop password. The device stays signed in after that. Staff pick their name and start working.

### Owner PIN and what the rules protect

- **Owner access asks only for the owner PIN**, checked on the device. There is no owner email or owner Firebase account to set up. Until an owner PIN is saved, the shop sign-in password works as the owner PIN. The first time it's used, the app checks it once against the shop account and saves it as a salted hash in the shop settings, so after that it also works offline. Change it under **Settings → Owner PIN**. One-off owner actions unlock for 10 minutes; the Owner button unlocks for 12 hours.
- Because the PIN is checked in the app, the rules let every account that can open the shop do owner tasks. Someone with the shop password and technical skill could get around the PIN. The rules still make sure that a laundry number can only be used once, payments are never edited or deleted (only marked **voided**), closings are never deleted, and audit log entries are write-once.
- Any account not on the allowed list sees "This account can't open the shop yet".

To add another shop login later (e.g. username `Branch2`), create it in Firebase **Authentication** as `branch2@labadabaw-pos.firebaseapp.com`, with its short password + `#labadabaw`. Then add `Branch2` in the app under **Settings → Sign-in accounts** (owner only). Removing it there locks that login out.

A short shop password is easy to guess, so keep the app's web address to the shop. If it ever leaks, change the password in Firebase Authentication (the new short password + `#labadabaw`) and sign in again on each device.

### Staying within the free plan

Firebase's free Spark plan includes 50,000 document reads and 20,000 writes per day, and 1 GiB of storage. To stay within it, each device keeps only the **last 21 days** of orders and payments loaded (`FB_WINDOW_DAYS`), plus every order that is unpaid or not yet delivered. Older records are fetched only when you search by date or open a customer's history. Usage is shown in the Firebase console under **Firestore → Usage**.

Download a backup regularly from **Settings → Database → Download full backup**.

### Offline

- Firestore keeps a copy of the shop's data on each device. Changes made offline are saved on the device and uploaded when the internet returns, even if the app was closed in between.
- `sw.js` (a service worker) keeps a copy of the app itself (page, icons and Firebase SDK) so it opens without internet. Change `VERSION` in `sw.js` when shipping a big update.
- A device needs to be online for its **first** sign-in. After that it stays signed in.
- Duplicate laundry numbers while offline: the device checks its own copy. If another device used the same number at the same time, the security rules refuse the upload when the device reconnects, and the staff see a message to re-enter that order with a new number.

### Other notes

- Laundry numbers are kept as text (`0088` stays `0088`). Each number can be used once: the number is the order's document ID and is saved in a transaction, so two devices can't take the same number at the same moment.
- Firebase SDK version: pinned to `12.19.0` (`FB_VER`), loaded from `gstatic.com`.

## Home-screen app icon

The app can be installed like a phone app. `manifest.webmanifest` and the icons in `icons/` provide it.

- **Android / Chrome (phone or computer):** the Job Orders screen shows **Install app**. You can also use the Chrome menu → **Add to Home screen** / **Install app**. The Labadabaw icon then opens the app full-screen, without the browser bar.
- **iPhone / iPad (Safari):** tap **Share → Add to Home Screen**.

This works on the hosted site (GitHub Pages or Firebase Hosting), which uses https. It does not work when `index.html` is opened as a local file.

## Updating the app

- **GitHub Pages:** push to `main` and the site updates within a minute or two.
- **Firebase Hosting:** run `firebase deploy --only hosting`.
- **claude.ai artifact:** republish `index.html` to the same artifact.

Data is kept across updates.

## Tests

Browser tests in `tests/` use [Playwright](https://playwright.dev/python/). Most run the app in local mode. `test_firebase_mode.py` runs it against a stand-in Firebase (`tests/fake_firebase/`) that enforces the same access rules as `firestore.rules`:

```bash
pip install playwright
python -m playwright install chromium        # or set CHROME=/path/to/chrome
python tests/test_smoke.py                   # mandatory tests 1-4 and 7-10: 600/650/705, 205 balance, dryer runs, duplicates, renumbering, price change
python tests/test_payments_next_day.py       # tests 5-6: next-day payment counts in that day's collections; two orders stay separate
python tests/test_gas_tank.py                # gas tanks: up to 2 x 220, used in order, already-used, replace empty
python tests/test_villa_house.py             # villa/house loads: gas tank only, not sales; owner can remove
python tests/test_rules_retry.py             # Firebase refuses some lists: clear message, lists come back by themselves
python tests/test_pay_methods.py             # Cash / MariBank / BPI, colours, old methods still counted
python tests/test_siri_summary.py            # Firebase: hidden summary/main for Siri (6 figures + sentence), kept current, not in the UI
python tests/test_mark_unpaid.py             # owner marks a paid job order unpaid again (payments voided, kept)
python tests/test_detergent.py               # detergent gallons (34 loads each), gallons used per report period
python tests/test_reports_cash.py            # cash received (by payment date, per staff), custom date range
python tests/test_remove_free.py             # removing a job order frees its number for reuse
python tests/test_reports.py                 # owner reports: daily/weekly/monthly, totals first, sales itemized per day
python tests/test_past_days.py               # add/edit previous job orders per day, payment corrections, records grouped by day
python tests/test_past_entry.py              # owner adds a past-dated job order (picked up / paid), counted on that day
python tests/test_close_shop.py              # CLOSE SHOP saves the day's snapshot, closes again with newer figures, goes to Who's working
python tests/test_job_orders.py              # staff menu, owner-only pages, mark paid/delivered, edit, remove, detailed reports
python tests/test_new_product.py             # simple Add Laundry, owner adds a product with stock, stock goes down/up, staff view-only
python tests/test_address.py                 # customer address copied to the order and the receipt
python tests/test_firebase_mode.py           # sign-in, rules (test 11 duplicate), shop limits, owner unlock, offline work + upload
python -m http.server 8765 & python tests/test_offline_start.py   # app opens with no internet
```

The owner can also run the pricing checks from inside the app: **Settings → Database → Run calculation checks**. They cover ₱600, ₱650 and ₱705 totals, the ₱205 balance, status changes, and laundry number handling.

Payment and delivery logic is in `index.html` under `calcOrder`, `payState`, `recordPayment`, `quickPay` and `setDelivered`.
