# Where the user's information lives

Three things carry over between conversations. Both jobseeker skills use this file, and the two copies must match.

| What | Call it | Title in their account | Kind | File fallback |
|---|---|---|---|---|
| Career bank | "your career record" | Jobseeker tracker | Same page, "Experience" and "Skills" tabs | `career_bank.md` |
| Target plan | "your plan" | Jobseeker plan | Claude document | `target_plan.md` |
| Job tracker | "your job tracker" | Jobseeker tracker | Interactive page, "Jobs" tab | `applications.csv`, `requirements.csv` |

## Finding them

At the start of a session, look in this order:

1. The user's artifacts, for those exact titles.
2. Attachments and project files, for the fallback file names.
3. In Claude Code, the working folder and `~/jobseeker/`.

If both a document and a file exist for the same thing, ask which is current. Never merge them silently.

## Creating them

Prefer the user's account: the tracker page described below for the career record and the jobs, and a Docs artifact for the plan. They stay in the account, any later conversation can find them, the user can read and edit them, and there is nothing to download or re-upload.

Before creating the first one, ask once, as a tap-to-answer question if you can: "Can I keep your career record on a private page in your Claude account, so it's there next time and you can edit it?" Offer "Yes, keep it in my account" and "No, give me files instead". The answer covers all three for the rest of the conversation. If the page or the plan already exists in their account, that is the answer: do not ask.

Use the exact titles above, and follow the artifact type's own instructions for creating and editing.

If the session cannot create one of these, use files for that one. Then the user has one habit to keep: download each updated file and add it to a Claude project, replacing the old copy. Explain that once, plainly.

## The tracker page

`assets/jobseeker-tracker.html` in the `jobseeker-agent` skill is the finished page. Publish it exactly as it is. Do not redesign it, rewrite it or put the user's data inside it: every user gets the same tested page, and the data lives in the page's own database.

1. Look for an artifact titled "Jobseeker tracker" first. Never create a second one.
2. If there is none, publish the file with that title. Declare the `db` capability with one rule, so that only the user can read or change the data even if the page is shared by accident: `{"rules": [{"path": "", "read": "owner", "write": "owner"}]}`. Also declare `desktop` if it is offered, as `{}`.
3. Fill it through your artifact database tools, following `tracker-format.md`.
4. Tell the user the page is ready, that they can tap anything to update it, and that in the Claude desktop app they can press "Put this on my computer" to give it its own icon.

**Updating the page.** The file has a `jobseeker-tracker-version` number near the top. If the published page has a lower number, publish the newer file over the same artifact, keeping its declared capabilities. The user's data is not affected. If the numbers match, leave the page alone.

If the session has no artifact database tools, the page cannot be shared with you, so use the CSV files instead.

If only `jobseeker-upskill` is installed, it has no copy of the page. Use an existing tracker, or the CSV files.

## The career record

It lives in four collections on the page. The user edits it in the "Experience" and "Skills" tabs, and you edit the same data.

| Collection | One document per | Fields |
|---|---|---|
| `experience` | Job, course, activity or award, `E001` | `kind` (`job`, `freelance`, `education`, `activity`, `award`), `title`, `org`, `location`, `start`, `end`, `context`, `status` |
| `facts` | Thing they did, `F001` | `entry` (the `E` ID it belongs to), `text`, `status`, `source` |
| `skills` | Skill or tool, `S001` | `name`, `group`, `level` (`learning`, `comfortable`, `strong`), `note` (where they used it), `status` |
| `about` | One document, `me` | `name`, `city`, `email`, `phone`, `links`, `looking_for`, `notes` |

- `status` is `confirmed` or `unverified`. The page shows "Please check" on anything unverified, with a button to confirm it.
- Dates are plain text such as "June 2021" and "Present".
- `group` for skills is one of: Tools and software, Technical, Communication, People and leadership, Organization, Licenses and certifications, Languages, Other. Add another only when the user's field really needs it: the page shows any group it finds.
- `looking_for` and `notes` are private and never go in an application. Keep stories, voice notes and open questions in `notes`.
- **IDs are never reused.** Take the number after the highest one in the collection, counting removed items. A document that says only `removed: true` is something the user took out: leave it, and do not restore it.
- Read a document just before changing it, change only the fields you mean to, and let the user's edits win.
- Before adding a skill or a fact, check it is not already there in other words.

If an older career record exists as a document or file and the page has none, offer to copy it onto the page once, then use only the page.

The plan follows the format in `career-paths.md`. The jobs follow `tracker-format.md`.

## Working copies for scripts

The scripts need plain files. Just before running one, save fresh copies of the collections it needs, each as a JSON array or as one JSON object per line: `experience.json`, `facts.json` and `skills.json` to build an application, or `jobs.json` to count skill gaps. Working copies are throwaway. Remake them before every run, never treat one as the real record, and do not hand them to the user.

## If the record is a file

`career_bank.md` follows `assets/career_bank_template.md`, with one fact per line and no tables, because the scripts read one fact per line. If the user edited it by hand: give a new line with no ID the next free ID, keep their wording on changed lines, and do not restore deleted ones.

## Privacy

These are private to the user unless they share them. When you first create one, remind them once not to share it, especially with a work account: together they show the whole job search.
