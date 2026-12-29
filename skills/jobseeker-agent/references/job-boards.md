# Stage 3: Find openings

## Boards

Checked December 2026. "Seen live" means recent listings were visible then. Others are well known but could not be confirmed, so check before recommending. Prices change: confirm before the user pays for anything.

### News and broadcast
| Board | Address | Notes |
|---|---|---|
| TVJobs | tvjobs.com | Seen live. Long-running broadcast board, with a salary database |
| JournalismJobs | journalismjobs.com | Seen live. Has TV/radio and communications/PR categories |
| RTDNA Career Center | careers.rtdna.org | Seen live. Trade association for broadcast and digital news |
| EntertainmentCareers.Net | entertainmentcareers.net | Seen live. Many local news producer posts |
| ShowbizJobs | showbizjobs.com | Seen live. Carries station group listings |
| State broadcasters associations | search "[state] broadcasters association jobs" | Texas (tab.org), Indiana, Missouri and Wisconsin seen live. Good for a specific region |
| CareerPage | careerpage.org | National job bank run by the state associations. Not confirmed |
| Medialine | medialinetalent.com | TV job bank. Could not be reached when checked |

### Video production
| Board | Address | Notes |
|---|---|---|
| ProductionHUB | productionhub.com/jobs | Seen live. Commercial, corporate and freelance video |
| Staff Me Up | staffmeup.com | Film, TV and crew. Free accounts limit applications |
| Mandy | mandy.com | Crew and production. Applying generally needs a paid plan |

### Communications
| Board | Address | Notes |
|---|---|---|
| PRSA Jobcenter | jobs.prsa.org | Seen live. Corporate, agency, university and nonprofit |
| Ragan Talent Hub | ragan.com/talenthub | Seen live. Internal and corporate communications. Some posts are old, so check dates |
| Mediabistro | mediabistro.com | Media, content and marketing. Free to search |

### Across all lanes
- LinkedIn and Indeed, because many corporate roles never reach a niche board.
- Government: usajobs.gov and governmentjobs.com, for public information officer and public affairs roles.
- Higher education: higheredjobs.com, for university communications and video.
- Nonprofit: idealist.org.
- Employers' own careers pages from the target plan. These are the most reliable source and the right place to apply.

For any other field, run "[field] job board" and "[field] professional association careers", then keep the boards that show recent dated listings.

## Search method

Search is the stage that can run in parallel. Each source can be searched without knowing about the others, and the pages are bulky while the useful result is a few lines. So when the session allows it, hand the sources to scouts (subagents) that run at the same time. Keep this conversation for the parts that need judgment: scoring against the career bank and talking with the user.

### 1. Plan

Take titles, markets, companies and search terms from the plan. If there is no plan, ask for title, place and any deal breakers. List the sources: target companies' careers pages, the niche boards for their lanes, sector boards, and general boards.

### 2. Choose a mode

- **Parallel:** you have a tool for starting subagents and three or more sources to cover.
- **Sequential:** anything else. Follow the Method in `scout-brief.md` yourself, source by source, and record results in the same JSON format so step 5 still works.

Some sessions start subagents only when the user asks for them. If yours does and they have not asked, ask once per conversation, as a tap-to-answer question if you can: "Search several job boards at once? It's faster." Offer "Yes, search several at once" and "No, one at a time". A yes counts as asking. Do not make them learn a phrase for it.

A single company or board is not worth splitting. Starting scouts has a cost, and it pays back only across several sources.

### 3. Split the sources

- Split by source, never by title. Each source goes to exactly one scout, and that scout tries every title there. Splitting by title sends several scouts to the same site and returns the same jobs several times.
- Use three to five scouts. A typical split: target company careers pages (two scouts if there are more than eight companies), niche boards for the main lane, niche boards for the second lane, sector and general boards.
- Give a scout at most six boards or eight company sites. Past that, it runs long and its results get thin.
- Give each scout only what it needs to search: titles, locations, exclusions and the date limit. Do not send the career bank, the user's name or pay expectations. Scouts do not score, and personal details should travel no further than the work requires.

### 4. Launch

- Start every scout in a single message so they run at the same time. Starting them one after another is a sequential search with extra overhead.
- Each scout's prompt is the brief from `scout-brief.md`, pasted in full, with its assignment filled in. Paste it rather than pointing to the file.
- If you can choose a model for scouts, a smaller and faster one is fine. The work is reading pages and copying fields.
- While scouts run, do not search their sources yourself.

### 5. Collect

Save each scout's reply as its own file, then merge:

```
python scripts/merge_leads.py scout_1.json scout_2.json scout_3.json
```

The script removes duplicates found by more than one scout, drops postings older than 45 days, and lists unreadable sources and bad data. Use it instead of merging by eye.

If a scout fails or returns something the script cannot read, run that scout once more. If it fails again, report its sources as not searched.

### 6. Judge

Score the merged leads against the career bank, using the must-haves each scout recorded. Open a posting yourself only when a top lead needs a closer look.

Then tell the user what was covered: which sources were searched, which blocked you, and which were not searched at all.

**Know the limits and say so.** Web search sees only part of what is posted. LinkedIn, Indeed and members-only boards often block automated reading. For every unreadable source, give the user its address and the exact search to paste, and ask them to send back links or text. Do not present a partial search as complete, and do not try to get around a login or a block.

Never list a job that nobody opened. Mark a lead "not confirmed open" if its status is `unconfirmed`.

## Scoring

Score out of 10 and show the reason in a few words:

- Core requirements met, with bank evidence: up to 5
- Fit with the target plan and stated preferences: up to 3
- Freshness and quality of the lead (posted recently, named employer, pay shown, someone the user knows): up to 2

Present at most ten, best first:

| Score | Title | Company and location | Posted | Pay | Why it fits | Main gap | Link |
|---|---|---|---|---|---|---|---|

Then recommend which one to apply to first.

## Red flags

Pay or bank details requested up front, interviews only by text chat, a personal email domain, a role that does not exist on the employer's site, vague pay with high-pressure language, or unpaid "test" work that looks like real production.

## After a search

If the user found the search useful and has no weekly check yet, offer one. `weekly-check.md` has the offer and the setup.

## Tracking

Add shortlisted jobs to the job tracker, following `tracker-format.md`. If the user decides against one, mark it `passed` instead of deleting it. Save the full posting text for anything they apply to, because postings disappear before interviews happen.
