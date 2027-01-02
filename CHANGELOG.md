# Changelog

## 2027-01-02 - Redirect generator

- Add a tool for website redesigns. Paste your old and new page addresses, check the matches, and copy 301 redirects for Apache, nginx, WordPress, Shopify, Squarespace, Netlify, or Cloudflare Pages.
- Explain how to change page addresses without losing search visitors, what we tested, and what the tool leaves out.
- Link it from the Services page, the SEO audit example, and the research lists.

## 2027-01-01 - MVP cost calculator

- Add a calculator for what a first version costs to build, and to change and host for a year. List the items, move some to "Later", and see what that saves. Copy the list to send to developers.
- Show the same list at three hourly prices from US government contract data, and the prices we found for hosting, email, and app stores.
- Link it from the Services page, the two MVP articles, and the research lists.

## 2026-12-31 - SEO audit example wording

- Say that each problem in the SEO audit example has a public fix. The old wording could suggest they were already fixed when we found them.

## 2026-12-31 - SEO audit example

- Publish a sample SEO audit report: 18 problems from eight of our own websites, in the order to fix them, with a link to each fix. Add what we left alone and how to judge an audit someone offers you.
- Add the report as a spreadsheet to download, with a way to check your own site for each problem.
- Link it from the Services page, the AEO audit example, and the SEO agent case study. Link the AI agent cost calculator from the case study.

## 2026-12-31 - Catch paused releases

- Fail the deploy workflow when the old version still answers some requests after a release. On December 30, a paused rollout was reported as a success.

## 2026-12-30 - AI agent mistakes

- Publish 50 mistakes our agents shipped that were fixed in December: what went wrong, how long each lasted, what caught it, and six questions to ask before an agent works for you.
- Add the full list to download, with a link to each change and its fix.
- Link the article from the Services page and the AI automation examples.

## 2026-12-30 - Remove the Plausible script

- Stop loading Plausible Analytics. Its server no longer answers with a valid certificate, so browsers blocked the script on every page. PostHog still counts visits.
- Update the privacy page to match.

## 2026-12-30 - AI agent cost calculator

- Add a calculator for what an AI agent costs per run and per month, including the time people spend checking and redoing its work, next to doing the job by hand.
- Compare the same job on eight Claude and GPT models, with prices checked today and the higher prices some of them charge for long requests.
- Link it from the Services page, the AI automation examples, and the research lists.

## 2026-12-29 - Tools and a skill file for SEO pull requests

- Explain in the SEO agent case study which tools a development team needs to ship SEO pages through pull requests, with four ways to run a coding agent on a schedule.
- Add a skill file to download, with the results of six trial runs on a sample website.
- Link the skill from the AI steering guide and the AI automation examples.

## 2026-12-28 - How each project is built

- Add a "How it's built" section to all 17 project pages: how the project works, what it's built with, key dates where public records show them, and links to related articles and our services.
- Say in each project page's title and search description that LVTD built it.
- Correct three descriptions: Nitpick now reviews GitHub pull requests as well as running from the command line, and PGSandbox databases can start from a template and last up to three hours. Say that some of the transactions on the Meliora Advisory site come from earlier firms.

## 2026-12-27 - AI automation examples

- Publish four jobs our agents do, with what starts each one, its limits, what went wrong, and five questions for choosing a first job.
- Add a downloadable list of 367 public code reviews by our review agent.
- Link the article from the Services page and the SEO agent case study.

## 2026-12-26 - Examples on the homepage

- List five examples of finished work on the homepage: an AI agent, two MVP articles, a client website, and an AEO audit.
- Say what LVTD builds in the homepage and Services page titles, and give search engines the site's name in the homepage data.

## 2026-12-25 - MVP scope example

- Publish the scope we wrote for CiteGuild, what happened to its 16 items by December, and a template to download.
- Link it from the Services page and the MVP timelines article.
- Remove the command-line tool from CiteGuild's project page: it was retired on December 24.
- Let a project profile carry its own sitemap date.

## 2026-12-24 - AI steering guide

- Show which steering files Claude Code, Codex, Kiro, Copilot, Cursor, and Gemini CLI read, and answer common questions about Claude Code, skills, and which files to write first.
- Replace or remove six dead links in the catalog and update ones that moved.
- Remove the skill install commands and repository links: that repository is private, so they no longer worked.
- Link the guide from the Services page.
- Import `AGENTS.md` from this repository's `CLAUDE.md`, so Claude Code always loads it.

## 2026-12-23 - AEO audit example

- Publish the audit behind today's site fixes: nine problems, buyer questions, steps for auditing another site, and a downloadable report.
- Link it from the Services page.

## 2026-12-23 - Site audit fixes

- Give each sitemap entry the date its page last changed. Remove the shared `SITE_LASTMOD` setting.
- Redirect `/projects/` to `/products/`, which lists the same projects. Project profiles keep their URLs.
- Load the Jev benchmark pages without fetching every answer's text for each comparison, and round costs in the chart labels.
- Keep the Jev article within the screen on phones.
- Name LVTD and its founder on the Services page, and LVTD in the homepage introduction.
- Correct the last-updated dates on the terms and privacy pages.

## 2026-12-23 - MVP timelines article

- Publish the build timelines of six LVTD products, with dates and evidence links from their public repositories and a downloadable table.
- Link the article from the Services page.
- Correct its summary: the first versions were ready, not all live, within two days.

## 2026-12-22 - SEO agent case study

- Publish a case study of 496 public pull requests from our SEO agent, with a downloadable list and the problems it caused.
- Link each service to examples of finished work.
- Set up the shared SEO foundation in `.seo/`.

## 2026-12-22 - IndexNow

- Notify IndexNow about sitemap pages after each deploy, and hourly for published, edited, or removed posts.

## 2026-12-22 - Analytics and error reporting

- Add optional PostHog pageviews and Sentry error reporting, and describe both in the privacy policy.

## 2026-11-18

- Rebuild lvtd.dev around the project directory, arcade, research, and blog. Retire the public service pages and checkout.

## 2026-11-17 - Games catalogue

- List released games at /games/ and serve each registered game at its own top-level URL.

## 2026-10-08 - CiteGuild website link

- Point CiteGuild to citeguild.com, retaining its repository link and logo.

## 2026-10-06 - ShipRust project

- Add ShipRust to active projects with its website, Rust SaaS starter description, and locally hosted official favicon.

## 2026-10-05 - Client work section

- Add a Client work table and jump link on the Projects page; move Meliora Advisory there while preserving its logo, website link, and website-only credit.

## 2026-10-04 - Staleaway project rebrand

- Rename PageFresh to Staleaway and point its website and public repository links to staleaway.com and LVTD-LLC/staleaway.
- Refresh its local logo from the current Staleaway website and record the source.

## 2026-10-04 - Archive hiring projects

- Move Talent Leads and Tech Job Alerts to the archive, retaining repository links and local logos.
- Remove their website links because LVTD no longer owns the domains.

## 2026-10-03 - Rowset website link

- Point Rowset's project website link to rowset.app, retaining its repository link and logo.

## 2026-10-02 - Browse Awesome and archive links

- Rename Awesome to Browse Awesome and point its website link to browseawesome.com.
- Remove website links from archived projects while retaining their public repository links.

## 2026-10-02 - Project and research tables

- Replace the project cards with accessible active/archive tables and locally hosted, source-verified logos for all 23 projects.
- Add a logo-free research table at /research/ for Jev Benchmark and AI Steering; preserve their existing URLs and add research navigation and sitemap coverage.
- Point CiteGuild to citeguild.dev; centralize catalog content and document logo provenance.

## 2026-10-01 - Project links and website credits

- Add explicit website and verified public repository links throughout the catalog; switch PGSandbox to pgsandbox.dev.
- Remove the retired Skills listing and move Ask HN Digest and LevReview to the archive.
- Add rasulkireev.com and Meliora Advisory with explicit website-only credits; retain the new product listings.

## 2026-10-01 - Current project portfolio

- Add TastefulKit, nitpick, Built with Rust, Built with Bend, LVTD Games, and Jev Benchmark to the active projects page.
- Restore Is It Keto as an active project with its live website link; move ReviewGate to the archive with its public repository link.
- Feature TastefulKit instead of ReviewGate in the homepage studio summary.

## 2026-09-29 - Reader-first Jev model guide

- Rewrite the benchmark article around overall, task-specific, and value winners, with methodology after the reader shortlist.
- Add four data graphics: overall Elo, six task winners, stacked value contributions, and saved-answer costs; animate bars once on entry with reduced-motion and no-JavaScript fallbacks.
- Replace revision-history metadata and inbound copy while preserving the article URL, OG image, and independently edited metadata.

## 2026-09-29

### Removed

- Remove this repository's ReviewGate PR-review GitHub Actions workflow; retain application CI and deployment workflows.


## 2026-09-29 - Jev value-score reader guide

- Expand Value v1 into a dedicated article section with the exact 70/30 formula, a source-checked Elo/cost/value comparison, and guidance for choosing or recalculating a personal tradeoff.

## 2026-09-28 - Expanded Jev study and social preview

- Update the article to the completed six-question, 2,436-comparison snapshot, revised leaders, practical-task findings, costs, value-score explanation, and data provenance.
- Add an article-specific social image and Open Graph/Twitter large-image metadata while retaining the default branding for other pages.
- Refresh the summary and benchmark inbound link without overwriting intervening editorial summary changes.

## 2026-09-28 — Native reasoning compatibility

- Map requested low effort to Mistral Medium 3.5's documented minimal mode, with effective request settings visible in answer details and public data.
- Restore explicit failed-truncation budget retries above a question's initial allowance without changing frozen inputs or inflating retries to the model ceiling.
- Classify reasoning-only length finishes as truncation, retaining charged usage and requiring explicit retry; preserve completed answers and frozen question profiles.


## 2026-09-28 — Benchmark results explorer

- Show five models per table with expand/collapse, sorting, and shaded numeric cells; remove eyebrow labels and the answer/judging coverage column.
- Add transparent value-v1 scoring from Elo and actual weighted answer cost, plus an accessible cost/quality plot and observed frontier.
- Publish a versioned, checksummed JSON evidence bundle and agent-readable methodology with explicit provenance and unknown-cost semantics.
- Add two idempotent practical question versions covering observational data analysis and source-grounded incident synthesis; preserve all existing results.


## 2026-09-28 - Jev benchmark launch study

- Publish a dated, illustrated study of 29 models and 1,624 Jev judgments, with task-level findings, saved-answer costs, and explicit methodology limits.
- Add a repository-owned rich article template while preserving escaped plain-text posts, seed publication metadata, and link the study from the benchmark and existing blog/home feeds.
- Make the repository-owned article body and slug read-only in admin with a clear PR editing path.
- Establish lightweight SEO voice, link, and private research-store pointers for future articles.

## 2026-09-28 - Durable benchmark jobs and real cost visibility

- Separate collected answers from fully judged coverage; show provider-reported saved-answer costs beside scores with explicit unknown/partial coverage.
- Persist attempt-level cost/audit history, safely backfill retained responses and historical snapshots, and keep completed outputs immutable during retries.
- Add a long-lived missing-work coordinator: overlap judging with generation, isolate blocked models, schedule bounded durable retries, recover interrupted calls as uncertain, and reserve OpenRouter credits before submission.
- Add a conservative $18 OpenRouter alert/pause threshold, administrative retry controls, and frozen per-question generation profiles.

## 2026-09-28 - Timed benchmark expansion

- Add 19 requested model variants and an equally weighted personal-advice question through an idempotent seed command.
- Add bounded parallel HTTP execution with main-thread database writes, lease heartbeat, fatal-error draining, UTC progress, and elapsed run timing.
- Support explicit first-attempt budget files and new-model budgets up to 65,536 tokens; preserve existing results and frozen inputs.

## 2026-09-28 - Reasoning headroom for explicit retries

- Permit an explicit retry ceiling of 65,536 tokens after production reasoning models exhausted 16,384; preserve default budgets and all successful work.

- Increase bounded ReviewGate review timeouts after repeated provider timeouts; review requirements and on-demand triggers are unchanged.

## 2026-09-27 - Explicit truncated-answer retries

- Add an opt-in bounded retry budget for answers truncated by reasoning/output
  token limits, retaining all completed answers and pairwise judgments.
- Show each answer's actual request budget rather than the model default.


## 2026-09-27 - Jev Benchmark

- Add a public Jev-judged model benchmark with per-question Elo, weighted overall
  rankings, coverage, full answers, decision probabilities, and methodology.
- Add admin-managed models/questions, immutable used inputs, persistent API audit
  records, resumable missing-work commands, unique pairs, and a runner lease.
- Seed ten OpenRouter models and three writing/programming/mathematics prompts;
  pin Jev 1.13.0 and keep all API calls behind an explicit management command.
- Add regression coverage for incremental runs, failures, ranking calculations,
  provider validation, HTML escaping, and admin permissions.
- Allow ReviewGate to publish its check result, preserving on-demand reruns.


## Unreleased

### Security

- Stripe webhook fulfillment now requires the exact configured Payment Link or Price ID,
  preventing unrelated products in the shared Stripe account from triggering emails.
- Stripe SDK webhook objects are normalized before product validation.
