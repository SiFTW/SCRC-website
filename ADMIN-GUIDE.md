# SCRC Website Administrator Guide (`sussexcancer.org`)

A plain-English guide to keeping the Sussex Cancer Research Centre website and Curated.co newsletter up to date — **no coding required**.

> **How the website works in 2 sentences:** All content lives safely in GitHub (`SiFTW/SCRC-website`), and you can edit everything visually through **Pages CMS** and approve weekly updates on **`/admin-sync`** — **no GitHub account required**. Whenever you click **Save** or **Approve & Publish**, the live website at **[sussexcancer.org](https://sussexcancer.org)** updates automatically in about **1 minute**.

---

## Essential Links to Bookmark

- **Visual Website Editor (Pages CMS):** [app.pagescms.org](https://app.pagescms.org) *(sign in with your invited email address — no GitHub account required — to add/edit Events, News, People, Stories, Jobs, and remove publications)*
- **Sync & Preview Updates Dashboard:** [sussexcancer.org/admin-sync](https://sussexcancer.org/admin-sync) *(unlock with your shared SCRC admin passcode to click **Get Latest Updates**, check/uncheck new papers, grants, or researchers, and publish live in 1 click)*
- **Newsletter Digest Copy Helper:** [sussexcancer.org/newsletter-digest](https://sussexcancer.org/newsletter-digest) *(1-click copy-ready Markdown for Curated.co)*
- **Curated.co Newsletter:** [sussexcancer.curated.co](https://sussexcancer.curated.co/)
- **Web Version of This Guide:** [sussexcancer.org/admin-guide](https://sussexcancer.org/admin-guide) *(printable)*

---

## 1. How to Add or Update Events

Events appear automatically on **[sussexcancer.org/events](https://sussexcancer.org/events)**. Upcoming events show at the top, and once an event's date passes it moves to **Past Events** automatically.

### Fastest Way for Themed Meetings (Blood, Brain, Breast & Gynae, Fatigue, Computational)

For regular SCRC themed group meetings, you don't need to re-type titles, descriptions, tags, or re-select images:

1. Open **[app.pagescms.org](https://app.pagescms.org)** and click **Quick Add Themed Meeting** in the left-hand menu. *(Works for all email-invited editors — no GitHub account required!)*
2. Choose the **Meeting Group** from the dropdown (Blood, Brain, Breast & Gynae, Fatigue, or Computational) and enter the **Meeting Date** (e.g. `2027-01-14`).
3. Leave **Start Time**, **End Time**, and **Location** blank to use that group's usual defaults — or type a new time (in normal 24-hour UK time; summer BST/GMT conversion happens automatically!) or room if changed. Optionally add speaker/agenda notes.
4. Switch **Create Event on Save** to **On** and click **Save** (top right).
5. Within ~15 seconds, the complete event (including the group's default image, summary, description, and theme tag) is created automatically and appears on `sussexcancer.org/events` in ~1 minute. You can also open it under **Events** afterwards to tweak any detail.

> **Tip:** If a group's regular room, usual time, image, or description ever changes permanently, you can update its defaults anytime in Pages CMS under **Event Templates (Themed Meetings)**.

### Adding a Custom / One-Off Event in Pages CMS (Visual Editor)

1. Open **[app.pagescms.org](https://app.pagescms.org)** and click **Events** in the left-hand menu.
2. Click **Add an entry** (to create a new event) or click an existing event to edit it.
3. Fill in the form fields:
   - **Event Title:** e.g. `Blood Cancer Research Themed Meeting`
   - **Start Date & Time (UTC ISO):** Use the format `YYYY-MM-DDTHH:MM:00Z`
     - Example: `2027-02-10T10:00:00Z` means **10 February 2027 at 10:00 AM** (UTC/GMT).
     - *Summer time (BST, late March to late October):* UK clocks are 1 hour ahead of UTC, so subtract 1 hour (e.g., a 2:00 PM BST meeting is `13:00:00Z`).
   - **End Date & Time (UTC ISO):** Same format, e.g. `2027-02-10T11:00:00Z`.
   - **Location:** Room, building, and/or `Online on Microsoft Teams`.
   - **Short Summary:** 1–2 sentences shown on the events listing card.
   - **Custom Sign-up / Registration URL *(optional)*:** Leave blank to automatically use the standard SCRC Events Sign-Up Google Form, or paste a TicketSource / Eventbrite / Teams registration link if the event has its own booking page.
   - **Sign-up Button Label *(optional)*:** Defaults to *"Sign up to attend"*.
   - **Featured Event:** Toggle **On** to highlight major events (like the Annual Symposium).
   - **Event Image:** Upload a poster or photo directly from your computer.
   - **Theme Tags *(optional)*:** Add tags such as `blood`, `brain`, `fatigue`, `computational`, or `breast`.
   - **Full Event Description:** Write full details, agenda, speaker names, and links using the rich-text editor.
4. Click **Save** (top right). Your event will appear on `sussexcancer.org/events` within ~1 minute.

### Alternative Method: GitHub Event Form

1. Go to **[github.com/SiFTW/SCRC-website/issues/new/choose](https://github.com/SiFTW/SCRC-website/issues/new/choose)** and click **Get started** next to **Add Event**.
2. Fill in the form and click **Submit new issue**.
3. On the right-hand sidebar, click **Labels** and add the **`publish`** label.
4. Wait ~30 seconds, open the Pull Request that appears under **Pull Requests**, and click **Merge pull request** to publish.

---

## 2. How to Add or Update News Articles

News posts appear on **[sussexcancer.org/news](https://sussexcancer.org/news)**, on the homepage, and automatically in the next **Newsletter Digest**.

### Easiest Method: Pages CMS (Visual Editor)

1. Open **[app.pagescms.org](https://app.pagescms.org)** and click **News Articles** in the left-hand menu.
2. Click **Add an entry** (or click an existing article to edit it).
3. Fill in the fields:
   - **Headline:** Clear, concise news title.
   - **Publish Date:** Pick the date from the calendar (format `YYYY-MM-DD`).
   - **Author:** Defaults to `Sussex Cancer Research Centre` (change if written by a specific person).
   - **Short Summary:** 1–2 sentences shown on news cards and previews.
   - **Featured Image:** Upload a landscape photo or graphic.
   - **Article Body:** Write the full story, add headings, bullet lists, or web links using the toolbar.
4. Click **Save**. The article goes live in ~1 minute.

> **Automatic researcher linking:** Whenever you mention an SCRC member's full name in a news article (for example, *Frances Pearl* or *Simon Mitchell*), the website **automatically** turns their name into a clickable link to their SCRC profile and adds the article to the **Featured in News** section on their profile page. You do not need to link SCRC researchers manually.

### Alternative Method: GitHub News Form

1. Go to **[github.com/SiFTW/SCRC-website/issues/new/choose](https://github.com/SiFTW/SCRC-website/issues/new/choose)** and choose **Add News Article**.
2. Fill in the fields, click **Submit new issue**, and add the **`publish`** label on the right sidebar.
3. Open the automatically created Pull Request and click **Merge pull request**.

---

## 3. How to Update Publications, Grants & Researcher Profiles

### The Good News: This Runs Automatically Every Monday

Every **Monday at 07:00 UTC**, an automated task (`Sync SCRC Publications & Discover Researchers`) checks public research databases and prepares a preview for you on **[sussexcancer.org/admin-sync](https://sussexcancer.org/admin-sync)**:

- **Publications (`/publications`):** Finds new cancer-relevant papers from **Europe PMC** and **ORCID** for SCRC members and researchers affiliated with University of Sussex, BSMS, University of Brighton, and local NHS Trusts. Automatically updates **Featured Papers**, clickable SCRC author links, Research Interest filters, and the **Field-Weighted Citation Impact (FWCI)** subtitle.
- **Recent Grants (on researcher profile pages):** Harvests active and 2024+ cancer-relevant grants (with £ amounts and external links where available) from **Sussex Elements**, **UKRI Gateway to Research**, **NIHR**, **OpenAlex**, and **ORCID**.
- **Newly Discovered Researchers (`/people`):** Proposes new directory profile pages when a Sussex/BSMS/Brighton/NHS researcher publishes a cancer paper.
- **Curated.co Newsletter Digest (`/newsletter-digest` & `newsletter/latest.md`):** Rebuilds the newsletter digest with all new papers, grants, website news, and follow-on funding since your last Curated.co issue.

### Your Weekly 2-Minute Task: One-Click Review & Approval (`/admin-sync`) *(No GitHub Account Needed!)*

The automation never changes the live website without a human check. Open **[sussexcancer.org/admin-sync](https://sussexcancer.org/admin-sync)** (sign in with your shared SCRC admin passcode):

1. Check the live status bar at the top — it shows **when the latest update ran** and whether a sync is currently running.
2. Click **Get Latest Updates** anytime to run a fresh check right away (a live spinner shows progress and refreshes automatically once finished).
3. Review every proposed **Publication**, **External Grant**, and **New Researcher** on screen — **uncheck any item** you don't want published (unchecked items are automatically excluded and permanently ignored on future syncs).
4. Click **Approve & Publish Selected Updates** (or **Dismiss Without Publishing**). Everything goes live on `sussexcancer.org` in ~1 minute!

*(You can also view the summary inside Pages CMS under **Weekly Sync & PR Approval**, or in GitHub Pull Requests.)*

### How to Remove a Publication Manually

If a paper on `/publications` isn't cancer-relevant or shouldn't be listed:

1. Open **Pages CMS → Remove Publications (Ignore List)**.
2. Click **Add an item** under **DOIs to Remove & Permanently Ignore**, paste the paper's DOI link (right-click the paper's DOI button on `/publications` → *Copy link address*), or paste its full title under **Paper Titles to Remove**.
3. Click **Save**. Within ~1 minute, the paper is removed from `/publications`, researcher profiles, and the newsletter digest — and permanently blocked so future Monday syncs won't re-add it.

### Editing People Profiles & Adding ORCIDs

In **Pages CMS → People Directory**, you can add a new member or update an existing person's photo, bio, role, or research interests at any time.

- **Tip:** Adding a researcher's **ORCID iD** (e.g. `0000-0003-1091-6349`) to their profile greatly improves automatic discovery of their papers and grants — especially for NHS clinicians and University of Brighton researchers.

### Updating Funded Projects & Follow-on Awards (`/funding`)

- Open funding call details (deadlines, application forms, process documents) and the list of SCRC-funded projects live in **`src/data/funding.json`** on GitHub.
- When a PI who received an SCRC pump-priming award or studentship wins external follow-on funding, the weekly sync detects it automatically if the funder is listed publicly. If **Sussex Elements** lists a new grant without a funder name, the newsletter digest flags it under **Admin Check Required** so you can check the link and add the verified funder URL, £ amount, and Lead PI (if different from the SCRC PI) to `src/data/funding.json`.

---

## 4. How to Get Updates for the Curated.co Newsletter

You no longer need to hunt through journals, grant portals, or recent news posts when putting together an issue of **SCRC News** on **[sussexcancer.curated.co](https://sussexcancer.curated.co/)**.

### Step-by-Step: Copying Content into Curated.co

1. *(Optional)* If you published a new News article today and want it inside the digest right away, open **[sussexcancer.org/admin-sync](https://sussexcancer.org/admin-sync)**, click **Get Latest Updates**, and click **Approve & Publish Selected Updates** once ready.
2. Open the unlisted administrator page: **[sussexcancer.org/newsletter-digest](https://sussexcancer.org/newsletter-digest)**.
3. Confirm the time window at the top:
   - By default, **Since Last Newsletter** is selected. The website automatically reads your Curated.co RSS feed (`sussexcancer.curated.co/issues.rss`) to detect the exact date of your last sent issue, so it shows **everything new since that issue** — and automatically omits follow-on grants or same-day news articles that were already sent.
   - Need a broader lookback? Click **Last 30 days**, **Last 60 days**, **Last 90 days**, or **Last 180 days**.
4. Review the five ready-to-paste sections:
   - **Follow-on Funding from SCRC-Funded Research** *(Suggested Curated.co category: Updates from the SCRC)*
   - **SCRC Website News** *(Suggested Curated.co category: News / Updates from the SCRC)* — includes individual **Copy: \<Article Title\>** pills at the bottom of the card so you can paste each story as its own Curated.co item.
   - **New & Recent External Grants** *(Suggested Curated.co category: Updates from the SCRC or For Researchers)*
   - **Our Latest Publications — Selected Highlights** *(Suggested Curated.co category: For Researchers)* — up to 8 top recent peer-reviewed papers.
   - **All SCRC Publications** *(optional full list for reference)*.
5. Click **Copy Markdown** on any section (or **Copy Full Digest** at the top), go to your draft issue in **Curated.co**, and press **Paste** (`Ctrl+V` on Windows / `Cmd+V` on Mac).
   - Everything is formatted specifically for **Curated.co's Markdown rules** (clickable `[text](url)` links that Curated converts into tracked links, bold/italics, and clean lists — with no unsupported HTML or tables).
   - You can toggle **Preview / Markdown** on any card to inspect the exact Markdown text before copying.
6. **Check for any yellow "Admin Check Required" banner:** If shown, it means an SCRC-funded PI has a new grant on Sussex Elements where the funder name wasn't listed — click the link to verify before announcing it.

### Alternative Way to Access the Digest (GitHub)

- **Latest file:** Open **[newsletter/latest.md](newsletter/latest.md)** on GitHub and click **Copy raw file** (top right of the file viewer), or click **Download `.md`** on `/newsletter-digest`.
- **Past monthly snapshots:** Saved automatically in **[newsletter/archive/](newsletter/archive/)**.

---

## Quick Routine Checklist

- **Weekly (Mondays, ~2 mins):** Open **[sussexcancer.org/admin-sync](https://sussexcancer.org/admin-sync)**, review any newly found papers, grants, or researchers (uncheck anything you want to exclude), and click **Approve & Publish Selected Updates**.
- **Whenever there is news, an event, a vacancy, or a new member:** Add or edit it in **Pages CMS** (`app.pagescms.org`) — using **Quick Add Themed Meeting** for regular group meetings — and click **Save**.
- **Before sending a Curated.co newsletter:** Open **[sussexcancer.org/newsletter-digest](https://sussexcancer.org/newsletter-digest)**, copy the sections you want, paste into Curated.co, and send!

---

## Frequently Asked Questions

**Do I need a GitHub account to keep the website up to date?**
No! Everything — adding events (including 1-click themed meetings), publishing news, removing publications, fetching and approving weekly updates on `/admin-sync`, and copying the newsletter digest — works using just your invited **Pages CMS** email login and your shared SCRC admin passcode.

**How long does it take for changes to appear on the live website?**
Usually **30 to 60 seconds** after clicking **Save** in Pages CMS or **Approve & Publish** on `/admin-sync`. Refresh the page if you don't see it immediately.

**What if I make a typo or mistake?**
No need to worry — just open the item again in Pages CMS, fix it, and click **Save**. Every previous version is automatically kept in GitHub's history, so nothing can ever be permanently lost.

**Can I also update the top announcement banner, Jobs, or Lived Experience Stories?**
Yes! All three are directly editable inside **Pages CMS** (`app.pagescms.org`) under **Site Settings & Links**, **Jobs & Vacancies**, and **Lived Experience Stories**.

**Why don't all University of Brighton or hospital grants appear automatically?**
The University of Brighton's Pure research portal currently blocks automated access, and NHS Trusts do not publish a public grant feed. Grants for Brighton and NHS researchers are still harvested automatically from **UKRI Gateway to Research**, **NIHR**, **OpenAlex**, and **ORCID** — encouraging members to keep their ORCID profile updated (and adding their ORCID in Pages CMS) ensures the best coverage.
