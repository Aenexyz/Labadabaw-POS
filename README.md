# Labadabaw POS — Laundry Tracker

A web app for daily laundry shop operations: job orders, payments, accounts receivable, deliveries, customers and daily closing reports. The whole app is one file, `index.html`.

**Run it:** host `index.html` (see Firebase setup below), or use the claude.ai version: https://claude.ai/artifact/JLGZL8cczWVGL3hhLMi3kU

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
- **Owner controls.** On Firebase, the owner account password; on claude.ai, an owner PIN. They cover prices, products, services, staff, business info, staff PIN, editing orders, changing laundry numbers, voiding, re-closing a day, backups and the audit log.
- **Audit log.** Every financial change is logged with the staff member, the time, and the values before and after.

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
4. **Publish the security rules.** Open `firestore.rules` and replace `owner@example.com` with the owner's email (lowercase). Paste the whole file into **Firestore Database → Rules** and click **Publish**.
5. **Host the app.** Either option works.
   - **GitHub Pages:** in this repo open **Settings → Pages**, set Source to **Deploy from a branch**, branch **main**, folder **/ (root)**, and save. The app will be at `https://aenexyz.github.io/Labadabaw-POS/`. (A free GitHub account can only publish Pages from a public repository.)
   - **Firebase Hosting:** `npm i -g firebase-tools`, then `firebase login`, then `firebase deploy --only hosting,firestore:rules --project labadabaw-pos` from this folder. You get `https://labadabaw-pos.web.app`.
6. **Allow the web address.** In **Authentication → Settings → Authorized domains**, add `aenexyz.github.io` if you used GitHub Pages. Firebase Hosting domains are already allowed.
7. **Set up the shop.** Open the app, type the **owner email** as the username, and enter the owner password. Fill in the setup screen: business name, prices and staff names. The shop account is already filled in.
8. On each counter device, sign in once with username **Labadabaw** and the shop password. The device stays signed in after that. Staff pick their name and start working.

### What each account can do (enforced by `firestore.rules`)

- **Shop account:** add job orders and customers, add new products, record payments, mark orders paid and delivered, close the day.
- **Owner account:** everything else. That includes changing prices and product prices, editing or voiding orders, changing laundry numbers, voiding payments, re-closing a day, managing staff and allowed accounts, and reading the audit log.
- Payments can never be deleted. The owner can only mark one **voided**, with a reason.
- Audit log entries are write-once.
- On the shop device, **owner settings ask for the owner account password**. Owner mode signs itself out after 10 minutes.
- Any account not on the allowed list sees "This account can't open the shop yet".

To add another shop login later (e.g. username `Branch2`), create it in Firebase **Authentication** as `branch2@labadabaw-pos.firebaseapp.com`, with its short password + `#labadabaw`. Then add `Branch2` in the app under **Settings → Sign-in accounts** (owner only). Removing it there locks that login out.

A short shop password is easy to guess, so keep the app's web address to the shop. If it ever leaks, change the password in Firebase Authentication (the new short password + `#labadabaw`) and sign in again on each device.

### Staying within the free plan

Firebase's free Spark plan includes 50,000 document reads and 20,000 writes per day, and 1 GiB of storage. To stay within it, each device keeps only the **last 21 days** of orders and payments loaded (`FB_WINDOW_DAYS`), plus every order that is unpaid or not yet delivered. Older records are fetched only when you search by date or open a customer's history. Usage is shown in the Firebase console under **Firestore → Usage**.

Download a backup regularly from **Settings → Database → Download full backup**.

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
python tests/test_smoke.py                   # pricing, duplicates, payments, price change, renumbering, audit
python tests/test_payments_next_day.py       # next-day payment counts in that day's collections; two orders stay separate
python tests/test_job_orders.py              # Job Orders: mark paid (GCash), mark delivered, collect-then-deliver
python tests/test_new_product.py             # add a new product from Add Laundry, duplicate names reuse the existing one
python tests/test_address.py                 # optional customer address, auto-fill, receipt
python tests/test_firebase_mode.py           # sign-in, unknown accounts blocked, owner setup, shop account limits,
                                             # same-moment duplicate number blocked, owner unlock on the shop device
```

The owner can also run the pricing checks from inside the app: **Settings → Database → Run calculation checks**. They cover ₱600, ₱650 and ₱705 totals, the ₱205 balance, status changes, and laundry number handling.

Payment and delivery logic is in `index.html` under `calcOrder`, `payState`, `recordPayment`, `quickPay` and `setDelivered`.
