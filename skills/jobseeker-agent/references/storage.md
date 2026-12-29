# Where the user's information lives

Three things carry over between conversations. Both jobseeker skills use this file, and the two copies must match.

| What | Call it | Title in their account | Kind | File fallback |
|---|---|---|---|---|
| Career bank | "your career record" | Jobseeker career record | Claude document | `career_bank.md` |
| Target plan | "your plan" | Jobseeker plan | Claude document | `target_plan.md` |
| Job tracker | "your job tracker" | Jobseeker tracker | Interactive page | `applications.csv`, `requirements.csv` |

## Finding them

At the start of a session, look in this order:

1. The user's artifacts, for those exact titles.
2. Attachments and project files, for the fallback file names.
3. In Claude Code, the working folder and `~/jobseeker/`.

If both a document and a file exist for the same thing, ask which is current. Never merge them silently.

## Creating them

Prefer the user's account: Docs artifacts for the record and the plan, and the tracker page described below. They stay in the account, any later conversation can find them, the user can read and edit them, and there is nothing to download or re-upload.

Before creating the first one, ask once, as a tap-to-answer question if you can: "Can I keep your career record as a private document in your Claude account, so it's there next time?" Offer "Yes, keep it in my account" and "No, give me files instead". The answer covers all three for the rest of the conversation. If any of the three already exists as a document, that is the answer: do not ask.

Use the exact titles above, and follow the artifact type's own instructions for creating and editing.

If the session cannot create one of these, use files for that one. Then the user has one habit to keep: download each updated file and add it to a Claude project, replacing the old copy. Explain that once, plainly.

## The tracker page

`assets/jobseeker-tracker.html` in the `jobseeker-agent` skill is the finished page. Publish it exactly as it is. Do not redesign it, rewrite it or put the user's data inside it: every user gets the same tested page, and the data lives in the page's own database.

1. Look for an artifact titled "Jobseeker tracker" first. Never create a second one.
2. If there is none, publish the file with that title. Declare the `db` capability with one rule, so that only the user can read or change the data even if the page is shared by accident: `{"rules": [{"path": "", "read": "owner", "write": "owner"}]}`. Also declare `desktop` if it is offered, as `{}`.
3. Fill it through your artifact database tools, following `tracker-format.md`.
4. Tell the user the page is ready, that they can tap a job to update it, and that in the Claude desktop app they can press "Put this on my computer" to give it its own icon.

**Updating the page.** The file has a `jobseeker-tracker-version` number near the top. If the published page has a lower number, publish the newer file over the same artifact, keeping its declared capabilities. The user's jobs are not affected. If the numbers match, leave the page alone.

If the session has no artifact database tools, the page cannot be shared with you, so use the CSV files instead.

If only `jobseeker-upskill` is installed, it has no copy of the page. Use an existing tracker, or the CSV files.

## Layout of the documents

The career record follows the sections in `jobseeker-agent`'s `assets/career_bank_template.md`. Each fact is its own bullet, such as `[F014] Produced the weekday 5 p.m. newscast (confirmed; interview)`. Do not put facts in tables, because the scripts read one fact per line. The plan follows the format in `career-paths.md`. The tracker follows `tracker-format.md`.

## Working copies for scripts

The scripts need plain files. Just before running one, save a fresh working copy from the document: export the career record as Markdown to `career_bank.md`, and save the tracker's `jobs` collection to `jobs.json`, either as a JSON array or as one JSON object per line. Working copies are throwaway. Remake them before every run, never treat one as the real record, and do not hand them to the user.

## When the user has edited by hand

People will type into their own record. That is welcome, so re-read before every write and let their edit win.

- A fact line with no ID is a new fact from the user. Give it the next free ID and mark it `(confirmed; added by user)`.
- A changed line keeps its ID and their wording.
- A deleted line is gone. Do not restore it.
- Two lines with the same ID: renumber the later one.

Tell them in one line what you tidied.

## Privacy

These are private to the user unless they share them. When you first create one, remind them once not to share it, especially with a work account: together they show the whole job search.
