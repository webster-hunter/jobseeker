# Job tracker format

One tracker is shared by two skills. `jobseeker-agent` adds jobs and their requirements. `jobseeker-upskill` reads them to find patterns. Both skills carry an identical copy of this file. `storage.md` says how to find the tracker or set it up.

The tracker is a page in the user's Claude account. The user taps cards on it, and you read and write the same data with your artifact database tools. Whatever either of you changes, the other sees.

## Jobs: collection `jobs`, one document per job

The document ID is the job ID: `J001`, `J002` and so on. Use the next free number and never reuse one.

| Field | Contents |
|---|---|
| `title`, `company` | As posted |
| `lane` | From the plan, such as "News" or "Corporate communications" |
| `status` | One of the values below |
| `applied`, `deadline`, `next_step_date` | YYYY-MM-DD, or left out |
| `next_step`, `location`, `pay`, `contact`, `files_sent`, `notes` | Plain text, or left out |
| `link` | The posting, starting with `https://` |
| `posting` | The full text of the posting, for any job the user applies to. Postings disappear before interviews happen |
| `reached_interview` | `true` once a job has reached an interview, whatever happened later |
| `requirements` | A list, described below |

Status values: `shortlisted`, `drafting`, `passed` (decided not to apply), `applied`, `interview`, `offer`, `rejected`, `no response`, `withdrawn`.

## Requirements: a list inside each job

```json
{"skill": "Internal communications", "type": "required", "kind": "experience", "rating": "partial",
 "evidence": "Weekly newsroom newsletter [F006]", "wording": "experience with employee communications"}
```

- `type` is `required` or `preferred`. `kind` is `skill`, `tool`, `experience` or `credential`. `rating` is `strong`, `partial` or `gap`, judged against the career record. The counts skip any entry with a different value.
- Log every distinct requirement, including the ones the user meets. Without those, nobody can tell how often a skill is asked for.
- Leave out boilerplate such as "team player" unless the posting makes a point of it.
- **Reuse skill names.** Read the names already in the tracker first. "Adobe Premiere", "Premiere Pro" and "video editing in Premiere" should be one name, or the pattern disappears. Keep truly different things apart: "Media relations" is not "Internal communications".
- Split compound lines: "Premiere and After Effects" is two entries.

## Things to learn: collection `upskill`, one document per item

IDs are `U001`, `U002` and so on. Fields: `skill`, `seen_in`, `action`, `proof`, `cost_time`, `target_date`, and `status`, which is `suggested`, `in progress`, `done` or `dropped`.

## Writing safely

- The user edits this page too. Read a document just before changing it, and change only the fields you mean to. Never replace a whole existing job, or you wipe their notes.
- A `requirements` list is replaced as a whole, so send the full list when changing it.
- Never delete a job unless the user asks. Use the status `passed` or `withdrawn`.

## File fallback

Without the page, keep the same data in two CSV files:

- `applications.csv`: Job ID, Title, Company, Lane, Status, Applied, Next step, Next step date, Deadline, Location, Pay, Link, Contact, Files sent, Notes. Keep each posting's text in its own file. When a job moves on from interview, write "reached interview" in Notes.
- `requirements.csv`: Job ID, Skill, Type, Kind, Rating, Evidence, Posting wording.
