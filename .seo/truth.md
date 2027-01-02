# Truth ledger

Claims the public site may make, with their source. Recheck a dated claim before repeating it.

| Claim | Source | Checked |
|---|---|---|
| LVTD offers autonomous AI systems, MVPs, apps and websites, and SEO/AEO | PRODUCT.md, /services/ | 2026-12-22 |
| Inquiries go to rasul@lvtd.dev; there are no deposit links | PRODUCT.md | 2026-12-22 |
| Meliora Advisory is client work, website build only | website/data/portfolio.json | 2026-12-22 |
| The SEO agent merged 496 pull requests on nine sites, September 12 to December 21, 2026 | static/data/seo-agent-pull-requests.csv, counted again through the GitHub API | 2026-12-22 |
| First versions of CiteGuild, Rowset, PGSandbox, Browse Awesome, SavedTrail, and TastefulKit were ready within two days of the first commit; the first big change came on day 1 to 60 | static/data/mvp-timelines.csv, from public commits, pull requests, and deployment runs | 2026-12-23 |
| Rasul Kireev founded and runs LVTD | Organization data in website/templates/website/base.html, /services/ | 2026-12-23 |
| The December 23, 2026 audit of lvtd.dev covered 33 pages and found nine problems; seven were fixed that day | static/data/aeo-audit-example.csv, pull request 56 | 2026-12-23 |
| On December 24, 2026, 30 active public LVTD repositories (no archives or forks) had 19 AGENTS.md, 12 DESIGN.md, 9 PRODUCT.md, 9 CLAUDE.md, and 8 TECH.md files in the root; 9 AGENTS.md files were over 200 lines and 6 over 32 KiB; 8 CLAUDE.md files only mentioned AGENTS.md and one was a symlink | GitHub API survey of default branches | 2026-12-24 |
| Which files each coding agent reads | The documentation linked in each row of the /ai-steering table | 2026-12-24 |
| CiteGuild's August 1, 2026 scope had ten items in and six deferred; on December 25, six of the ten were still in place, four had been removed or replaced in full or in part, and none of the six had been built | PRODUCT.md in LVTD-LLC/citeguild at 8d16768 and 95711b9, and the pull requests linked in the article | 2026-12-25 |
| CiteGuild is free, has a waitlist, and offers MCP and API search; its command-line tool was removed on December 24, 2026 | LVTD-LLC/citeguild pull requests 75, 148, 160 | 2026-12-25 |
| On December 27, 2026, the Built with Rust jobs board listed 50 jobs, added on 14 of the 16 days from December 11 to 26; at least three had been closed by the employer | builtwithrust.com sitemap and jobs feed (the feed stops at 50 entries, so use the sitemap for the total) | 2026-12-27 |
| Nitpick left a score on 367 pull requests in 17 public LVTD repositories from December 13 to 26, 2026: 234 scored 5 out of 5 and 133 scored 4 or lower. Of 508 pull requests created there from December 14 to 26, 151 had no score | static/data/ai-code-review-record.csv, from the GitHub API | 2026-12-27 |
| What each project is built with, how it works, and its key dates | Each project's public repository (README, TECH.md, dependency files, first commit) and static/data/mvp-timelines.csv; shiprust.com and djass.dev for those two, whose repositories are private; the public page source for Meliora Advisory | 2026-12-28 |
| Our agents run on OpenClaw's scheduler, and tests on the nine sites in the case study run in GitHub Actions | The scheduled job itself; .github/workflows in each public repository | 2026-12-29 |
| Where the four scheduling options run, and their limits | The documentation linked for each option in the case study | 2026-12-29 |
| Claude Code followed the SEO change skill in six runs on a made-up site: two corrected a wrong fact, two improved an existing page, two stopped because tests were failing. None merged, and no page was viewed in a browser | Local test on December 29, 2026 with a stand-in for the GitHub CLI; record kept privately | 2026-12-29 |
| Claude and GPT token prices, cache prices, and long-request limits in the AI agent cost calculator | website/data/agent_prices.json, from the price pages linked there. Recheck when a vendor changes prices or releases a model, and by 2027-02 | 2026-12-30 |
| 50 mistakes in 14 public repositories were shipped by our agents' GitHub account and fixed by it from December 1 to 29, 2026; all 46 changes that caused them had passed their automated checks; 32 were fixed within an hour and 12 lasted over a day | static/data/ai-agent-mistakes.csv, from the GitHub API; the choice and grouping of mistakes is our judgment | 2026-12-30 |
| The 18 problems in the SEO audit example were found on eight LVTD websites and fixed from September 19 to December 22, 2026 | static/data/seo-audit-example.csv, with the public pull request for each; the choice, grouping, and order are our judgment | 2026-12-31 |
| On January 1, 2027, the GSA price data had 3,060 hourly prices for job titles containing "software developer", from 882 companies: a quarter at or below $110, half at or below $137, three quarters at or below $169 | website/data/mvp_rates.json, from the public GSA ceiling rates API. The data changes daily; read it again by 2027-04 | 2027-01-01 |
| Hosting, email, and app store prices in the MVP cost calculator | The price pages linked in its table; recheck by 2027-04 | 2027-01-01 |
| On January 2, 2027, redirect rules for 356 addresses led to the right place on Apache 2.4.71 and nginx 1.26.3, with and without a final slash, on a plain site and on one that serves /about from about.html. An earlier version looped on the second | Local test with Debian packages; rerun it when static/js/redirect-generator.js changes | 2027-01-02 |
| Redirect formats and limits for Netlify, Cloudflare Pages, Shopify, Squarespace, and the WordPress Redirection plugin | The documentation linked on /redirect-generator/ and Shopify's sample CSV; recheck by 2027-07 | 2027-01-02 |

## Do not claim

- That the redirect generator keeps rankings, or that its WordPress, Shopify, Squarespace, and Cloudflare output was tried on a live site.

- That the calculator's example days, or the GSA prices, are LVTD's rates or what our own MVPs cost. We publish neither.
- That the 18 problems came from one audit, are everything we found, or show how common each problem is. Nor that fixing them brought visitors.
- An error rate for our agents. The 50 mistakes are only those noticed, fixed, and traced to an earlier change.
- That the AI agent cost calculator matches a real invoice, or what our own agents cost to run. We haven't compared or published either.
- Traffic, ranking, or revenue results from the SEO agent. The case study counts changes, not outcomes.
- That a person reviewed each SEO change. Most were merged without one.
- That the SEO change skill improves traffic, or that it was tested on a real site or in Copilot.
- That the audit fixes brought traffic, or how often AI assistants mention LVTD. Neither was measured.
- Whether CiteGuild is a success, or how many members come back to search. Its public changelog only counts 134 MCP searches over 45 days to mid-December, 42 of which failed.
- Client names, details, or metrics that are not already public.
- That client MVPs take two days. The six timelines are recent products of our own, and five started from our templates. TuxSEO, an older one, took longer.
- How often Nitpick's findings are right, or that a low score means a real mistake. Neither was measured.
- Hours or money saved by our agents, or how many people get the Bend newsletter.
