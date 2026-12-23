# Modernization plan: OldBooks

**Today:** one PHP application and its MySQL database on one virtual machine. Releases happen once a month on Friday night. The shop is closed for 30 minutes, files are copied by FTP and the database is changed by hand. Last month a failed release took the shop down for 4 hours.

**Goal:** weekly releases with no downtime and a rollback in seconds.

## 1. First step: Replatform

I would start with **Replatform** ("lift, tinker and shift"). The PHP code stays the same, but it is packed into a Docker image and the database moves to a managed MySQL (Amazon RDS) with automatic backups.

- **Rehost** alone would move the same problems to a new machine: manual FTP releases, downtime and a database on the same server.
- **Refactor** (rewriting everything as services) is too big and too risky as a first step for a small team.
- Replatform fixes the release process quickly and keeps the code the team already knows. Later services can be split out step by step.

## 2. Target picture

```
                 browser
                    │
                    ▼
        ┌───────────────────────┐
        │  Gateway (ALB / nginx) │   presentation layer
        └──┬─────────────┬───────┘
           │ /api/search │ everything else
           ▼             ▼
   ┌──────────────┐  ┌──────────────────────────┐
   │ search (NEW) │  │ OldBooks PHP app          │   application layer
   │  service     │  │ blue + green copies       │
   └──────┬───────┘  └──────┬───────────┬───────┘
          ▼                 ▼           ▼
   ┌──────────────┐  ┌───────────┐ ┌──────────────┐
   │ search index │  │ Redis     │ │ MySQL (RDS)   │   cache and data layer
   │ (own data)   │  │ cache     │ │ + backups     │
   └──────────────┘  └───────────┘ └──────────────┘
```

- **Gateway:** one address for users. It sends each path to the right service and switches between blue and green.
- **App:** the PHP monolith in a container, running as two colours.
- **New services:** taken out of the monolith one at a time, each with its own code, image and data.
- **Cache:** Redis keeps the book list and prices that change rarely, so MySQL gets less load.
- **Database:** managed MySQL with daily backups and point-in-time restore.

## 3. First service to take out: Search

With the strangler fig pattern I would take out **book search** first:

- It is used on almost every visit, so making it faster helps every customer.
- It only reads data (titles, authors, prices), so it is low risk: if it fails the shop can fall back to the old search or show "Search is not available".
- It has a clear border: one path in the gateway (`/api/search`) can send it to the new service while everything else stays in PHP.

Orders and payments stay in the monolith until the team has experience, because a mistake there costs money.

## 4. How releases will work

**Strategy:** blue/green behind the gateway, plus a canary for risky changes.

1. CI builds an image with a version tag (for example `oldbooks:2027.01.15`) and runs the tests.
2. The new image starts on the idle colour, which gets no customers yet.
3. A script checks the idle colour's `/health` page. If it is not healthy the release stops.
4. For a risky change, 10% of users go to the new colour first (canary), then 50%, then 100%, while the team watches errors and response times.
5. The gateway switches all users to the new colour with a reload. No connection is dropped.

**Rollback:** the old colour keeps running, so a rollback is one command (`./release.sh blue`) and takes about one second. No files are copied and nothing is rebuilt.

**Releases move from Friday night to a normal working day**, when the whole team is there to watch.

## 5. How database changes will work

- **Backups:** an automatic backup every day and a manual backup right before every migration. A restore is practised once a month, and the restore time is measured.
- **Expand and contract:** every change must work with both the old and the new version of the app.
  - Expand: only add (new tables, new columns with a default).
  - Release the code that uses the new columns, behind a feature flag if needed.
  - Contract: remove old columns only in a later release, when no running version reads them.
- **Who and when:** migrations are SQL files in Git (`db/migrations/`), reviewed in a pull request like code. The release pipeline runs them **before** the new app version goes live. Nobody changes the production database by hand.

## 6. Three risks and what to do about them

| Risk | What I would do |
|---|---|
| A migration breaks the running app, so both colours fail because they share one database. | Only expand and contract changes. Take a backup right before every migration. Test the migration on a copy of the production data first. |
| The team does not know Docker and pipelines yet, so releases are slow or wrong at the start. | Start with one service and one pipeline. Write a short runbook. Practise a release and a rollback on staging before the first real one. |
| Running two colours, a cache and new services costs more money and is harder to monitor. | Run the idle colour small and only during releases. Add central logs and alerts for errors, response time and database load from day one. |
