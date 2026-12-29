# Job tracker format

One tracker is shared by two skills. `jobseeker-agent` adds jobs and their requirements. `jobseeker-upskill` reads them to find patterns. Both skills carry an identical copy of this file.

`storage.md` says where the tracker lives and how to find or create it. If the user edited cells by hand, keep their edits.

## Sheet 1: Applications (one row per job)

| Column | Contents |
|---|---|
| Job ID | J001, J002 and so on. Never reused |
| Title | As posted |
| Company | |
| Lane | From the target plan, such as "News" or "Corporate communications" |
| Status | One of the values below |
| Applied | YYYY-MM-DD, blank if not applied |
| Next step | |
| Next step date | YYYY-MM-DD |
| Deadline | YYYY-MM-DD |
| Location | |
| Pay | As posted |
| Link | |
| Contact | |
| Files sent | |
| Notes | |

Status values: `shortlisted`, `drafting`, `passed` (decided not to apply), `applied`, `interview`, `offer`, `rejected`, `no response`, `withdrawn`.

When a job moves from interview to rejected, write "reached interview" in Notes so that is not lost.

## Sheet 2: Requirements (one row per requirement per job)

| Column | Contents |
|---|---|
| Job ID | Matches Applications |
| Skill | Short standard name, such as "Internal communications" |
| Type | `required` or `preferred` |
| Kind | `skill`, `tool`, `experience` or `credential` |
| Rating | `strong`, `partial` or `gap`, judged against the career bank |
| Evidence | A few plain words, then career bank fact IDs in brackets. Or what is missing |
| Posting wording | The requirement in a few of the posting's own words |

- Log every distinct requirement, including the ones the user meets. Without those, nobody can tell how often a skill is asked for.
- Leave out boilerplate such as "team player" unless the posting makes a point of it.
- **Reuse skill names.** Read the existing Skill column first. "Adobe Premiere", "Premiere Pro" and "video editing in Premiere" should be one name, or the pattern disappears. Keep truly different things apart: "Media relations" is not "Internal communications".
- Split compound lines: "Premiere and After Effects" is two rows.

## Sheet 3: Upskill plan (added by jobseeker-upskill)

| Skill | Seen in | Action | Proof it will produce | Cost and time | Target date | Status |
|---|---|---|---|---|---|---|

Status is `suggested`, `in progress`, `done` or `dropped`.
