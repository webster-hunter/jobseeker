# Stage 4: Tailored applications

## Process

1. **Get the posting.** Open the link. If it cannot be read, ask the user to paste the text. Never tailor to a guess based on the title.
2. **Break it down.** Pull out: must-haves, nice-to-haves, repeated words, required materials, how to apply, deadline, and named people.
3. **Check the norms.** Use the table below, then run a quick search for that employer or sector. The posting's own instructions always win.
4. **Show a fit check before drafting:**

   | Requirement | Your evidence, in plain words | Strength: strong, partial or gap |
   |---|---|---|

   Say plainly whether it is worth applying. Ask about partials and gaps, since the user often has unrecorded experience. Add the answers to the bank.

   Then log the job, the full posting text and every requirement in the job tracker, following `tracker-format.md`. Do this even for requirements they meet, and even if they decide not to apply (status `passed`). The `jobseeker-upskill` skill depends on these rows to spot repeated gaps.
5. **Draft**, build with the script, run the claim review, look at the result, fix, deliver.
6. **Hand over** the files, the gaps they may be asked about, any materials only they can supply (work samples, references). Leave the tracker status at `drafting` until the user says they sent it, then set `applied` and the date.

## What each sector expects

General conventions for the United States. Research other countries: photos, length and personal details differ.

| Sector | Length | Order | Work samples | Letter |
|---|---|---|---|---|
| Most private-sector jobs | 1 page, 2 with long experience | Header, summary if useful, experience, skills, education | Only if asked | Short, if there is a place for one |
| Technology | 1 to 2 pages | Header with links, skills, experience, projects, education | Code or project links help | Often optional |
| Design and creative | 1 page | Header with portfolio link, experience, tools, education | Portfolio essential, each piece with role stated | Short |
| Healthcare and other licensed work | 1 to 2 pages | Header, licenses and certifications, experience, education | Rarely | Short |
| Schools | 1 to 2 pages | Header, certifications, experience, education | Lesson samples if asked | Usually expected |
| Trades, hospitality and retail | 1 page | Header, licenses and tickets, experience, skills | Photos of work for some trades | Often not needed |
| Government | As the posting states. Often longer and very literal | Match the announcement's wording. Include hours and dates if asked | As requested | As requested |
| University staff | 1 to 2 pages | Header, summary, experience, skills, education | If the role calls for it | Usually expected |
| Academic teaching or research | CV, no page limit | Education, positions, teaching, publications or creative work, service, awards | As requested | Yes, plus statements if asked |

"CV" means a full academic record in the United States and usually a two-page resume in the UK and Ireland. Check which one is meant.

The matching guide in `fields/` has more detail for its sectors and wins over this table. For a field with no guide, use the "Field notes" in the plan, or research it as `fields/README.md` describes.

**Work samples.** Say what the user was responsible for on each one. The user must check that links open without a login and that they are allowed to share the material.

## Resume rules

- Put the best evidence for this posting in the top third.
- Bullets: what was done, at what scale, and what came of it. Start with a verb. One or two lines each. Four to six for the most recent relevant job, fewer for older ones.
- Use the posting's own words where they are true. If it says "internal communications" and the bank shows that work, use that phrase. Do not stuff keywords or hide text.
- Give context an outsider needs: what the employer does and its size, for example "regional hospital, 400 beds", only if the record has the figure.
- A summary helps in a career change: two or three lines linking the background to the role. Skip it for a straightforward move in the same field.
- Reverse chronological order. Avoid purely skills-based layouts, which look like something is being hidden.
- Single column, standard headings, no text boxes, tables, icons or photos. Application systems can misread them.
- Do not add "References available on request". Provide references if the posting asks.

## Cover letter rules

Under 300 words, three or four paragraphs:

1. The role, and the single strongest reason they fit. No throat-clearing.
2. One specific story from the bank that proves it.
3. Why this employer, using something real and current that you looked up. Ask the user to confirm it matches what they know.
4. If changing fields, name the change directly and say why it makes sense. Close simply.

It should sound like the user. Use their own phrasing from the interview, and ask for a writing sample if you have none. Do not claim they watch, read or admire something unless they said so.

If the bank has no answer for "why this employer", ask rather than invent enthusiasm.

## Building the files

Write the content as JSON, then run the builder from the skill folder. It checks claims against the bank, then makes a plain, readable .docx, a .txt for paste-in forms, and a .pdf if LibreOffice is available.

```
python scripts/build_application.py resume.json --bank experience.json facts.json skills.json --out output/
```

Those are fresh working copies of the career record, made as `storage.md` describes. If the record is a file, use `--bank career_bank.md`.

It needs `python-docx` (`pip install python-docx` if missing). See `assets/example_resume.json` and `assets/example_letter.json` for the format. Set `"type"` to `resume`, `cv` or `letter`.

- `refs` lists the IDs behind each claim: `E` for a job or degree heading, `F` for something they did, `S` for a skill or tool. Every bullet, summary and letter paragraph needs them. For text that makes no claim about the user, such as why the employer appeals, use `"refs": ["none"]`.
- A heading's job title and employer must read exactly as in the record. A plain-language gloss can follow in parentheses.
- A skill marked as still being learned is blocked unless the line says so, for example "SharePoint (learning)".
- The build stops if an ID is missing or unverified, or if a number in the text is not in the cited facts. Fix the text or ask the user, in plain words: what you need, not what failed. Do not mark something `none` to get past the check.
- The check only covers IDs and digits. It cannot tell if the wording overstates a fact. That is what the claim review is for.

Name files `Lastname_Firstname_Company_Resume`. Use `"file_name"` in the JSON.

If scripts cannot run, produce the same content as a document with whatever tools are available and do the claim check by hand.

## Claim review

Whoever drafted a line is the worst judge of whether it overstates, so this is a separate step with its own input. The build writes `<file_name>_claim_check.md`: every line of the document beside the bank facts it rests on.

- **Independent review:** if you have a tool for starting subagents and the user has asked for an independent check, start one reviewer. Its prompt is `review-brief.md` pasted in full, followed by the claim check sheet. Send nothing else: no conversation, no posting, no bank. A reviewer that never saw the drafting has no stake in the wording.
- **Otherwise:** do the review yourself as its own pass, before looking at layout. Go down the sheet row by row with the checks in `review-brief.md`.

In sessions that start subagents only on request, offer the independent review once, on the first application in a conversation: "Want a second reviewer to check this against your record before you send it?" Make it a tap-to-answer question if you can. A yes counts as asking.

Fix every finding, or take it to the user if only they can settle it, then rebuild and review the changed lines again. Never deliver with an open finding. Tell the user in one line that the claims were checked and how.

The sheet holds personal details. Keep it as a working file unless the user asks to see it.

## Before delivering

- Convert the PDF to images and look at every page. Fix awkward breaks, a second page with only a few lines, and overflowing headers.
- Read the posting once more. Is everything it asked for included?
- Is the company name right everywhere? A leftover name from the last application is the classic mistake.
- Are dates and titles the same across the resume, letter and LinkedIn?
- Would the user be comfortable explaining every line in an interview?
