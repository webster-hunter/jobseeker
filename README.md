# Jobseeker

A job search assistant that lives inside Claude. It works for any kind of job, whether you're looking for your first one, a better one, or a different line of work.

Think of it as a career agent that:

- **Learns your whole career** from your resume and a short conversation
- **Helps you decide what's next** and which job titles you can go after
- **Finds openings** on the job sites your field uses
- **Writes your resume and cover letter** for each job, without making anything up
- **Notices what you keep missing** across the jobs you apply to, and suggests what to do about it

It never applies for you or contacts anyone. You read everything and you press send.

## Set up in 3 steps

You need a Claude account and about five minutes on a computer. **Use a personal account, not one from work.** A company that runs a Claude account may be able to see what's in it. After that, your phone works too.

**Step 1. Download the file.**
[Download jobseeker.plugin](https://github.com/webster-hunter/jobseeker/raw/main/dist/jobseeker.plugin) and save it anywhere. You don't need to open it.

**Step 2. Add it to Claude.**
Go to [claude.ai/plugins](https://claude.ai/plugins). Click **Add**, then **Upload plugin**, and pick the file you just downloaded.

**Step 3. Check one setting.**
In Claude, open **Settings**, then **Capabilities**. Make sure **Code execution and file creation** is turned on (it may be called **Create and edit files**). Make sure web search is on too.

That's it.

## Your first conversation

Start a new chat and type:

> Help me with my job search.

Claude will offer you a few choices to tap. For your first time, pick **Build or update my career record**, then attach your resume. Old versions help too.

Here's what to expect:

- **It takes 20 to 30 minutes.** Claude asks about your work a few questions at a time. Details that feel too routine to mention are often the useful ones.
- **Claude asks to keep your career record on a private page in your account.** Say yes. This is what lets it remember you next time.
- **You only do this once.** After that, you just add new things as they happen.

## Things you can say

| You want | Say something like |
|---|---|
| A plan | "What should I do next? I'm torn between staying in teaching and moving to corporate training." |
| Job openings | "Find jobs that match my plan." |
| An application | "Write a resume and cover letter for this job: [paste the link]" |
| An honest opinion | "Is this one worth applying to? [paste the link]" |
| To log progress | "I applied to the hospital job today." or "I got an interview at the bank." |
| To know what to learn | "What skills keep coming up that I don't have?" |
| To add something | "Add to my record: our team won the regional service award and I ran the project." |
| A weekly update | "Check for new openings every Monday." |

Not sure what to ask? Say "Help me with my job search" and tap a choice.

## Where your information is kept

Claude keeps two private things in your Claude account. You'll find them under **Artifacts**:

- **Jobseeker plan:** the job titles, places and companies you're aiming for
- **Jobseeker tracker:** a page with your jobs, experience and skills

You can open and edit both yourself, and Claude picks up your changes.

Keep them to yourself. Together they show your whole job search, so don't share them, especially with a work account.

## Your page

Claude makes your page when it builds your career record. Or say "Set up my job tracker." It has five tabs:

- **Jobs:** tap one to say where it stands (applied, interview, offer) or add a next step.
- **Experience:** your jobs, education and activities. Tap one to fix it or add something you did. Anything marked **Please check** needs a yes from you before Claude will use it.
- **Skills:** add a skill, say how well you know it, or remove it.
- **Gaps:** what employers keep asking for that you don't have yet. If you do have it, press **I have this one**.
- **To learn:** what Claude suggested, and how it's going.

Claude sees whatever you change, and you see whatever Claude adds.

**Want it as its own app?** Open the page in the Claude desktop app and press **Put this on my computer**. It gets its own icon, like any other program. If you don't see the button, your version of Claude doesn't offer it, and the page works the same without it.

## Good to know

- **Tell Claude what happens.** Say when you apply, hear back or get an interview. The skill gap check gets useful at around five applications and better after ten.
- **Some job sites block Claude.** LinkedIn, Indeed and members-only sites often can't be read. Claude will give you a search to run yourself. If a job link won't open, paste the job description instead.
- **It won't make things up.** Every line in your resume has to come from your career record, and Claude checks before it hands anything over. Still read every line before you send it.
- **Test your work sample links** in a private browser window, and make sure you're allowed to share the work.
- **Keep private things out.** Don't add Social Security numbers, passwords, or confidential information from your employer.

## Getting a newer version

Download the file from step 1 again. Go to [claude.ai/plugins](https://claude.ai/plugins), open Jobseeker, and choose **Upload new version** from its three-dot menu. If you don't see that, remove the old one and add the new file. Your page and your plan aren't touched.

## If something goes wrong

- **Claude won't accept the file.** Use these two files instead, and upload each one the same way: [jobseeker-agent.skill](https://github.com/webster-hunter/jobseeker/raw/main/dist/jobseeker-agent.skill) and [jobseeker-upskill.skill](https://github.com/webster-hunter/jobseeker/raw/main/dist/jobseeker-upskill.skill). If your sidebar says **Customize** instead of **Plugins**, go to **Customize**, then **Skills**, and upload there.
- **Claude doesn't seem to be using it.** Go to [claude.ai/plugins](https://claude.ai/plugins) and check it's switched on. Then say "Use the jobseeker skill."
- **Claude doesn't remember you.** Ask "Can you find my Jobseeker tracker?" If it can't, look under **Artifacts** for it and paste its link into the chat.
- **You don't get a Word or PDF file.** Check the setting in step 3.
- **Claude gives you files to download instead of saving documents.** Your account can't make documents this way, so Claude is using files. Create a project in Claude called "Job search", add each file Claude gives you, and replace the old copy whenever Claude gives you a newer one. Start your job search chats inside that project.

Official help from Anthropic: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

---

# More detail

Everything below is optional reading.

## How it works

There are two skills in the bundle.

**jobseeker-agent** has four jobs:

1. **Career record.** It turns your resumes and an interview into a list of facts, each one traceable to where it came from.
2. **Direction.** It rates job titles as ready, stretch or later, then lists markets and target companies.
3. **Search.** It checks employers' own careers pages first, then industry job boards, then general ones. It opens each posting before listing it.
4. **Applications.** It compares you to the posting requirement by requirement, tells you plainly where you fall short, then writes the documents.

**jobseeker-upskill** counts how often each skill comes up short across the jobs you applied to. Before it recommends anything, it asks whether you really lack the skill, or have it and never wrote it down. It suggests three things at most.

## Fields

The skill works for any field. It has a detailed guide for **news, video production and communications**, with checked job boards and application norms. For anything else, Claude researches your field's job boards, licenses and resume customs live, then saves what it finds in your plan.

Want a guide for your field? Copy the headings in `skills/jobseeker-agent/references/fields/media.md` and fill them with facts you've checked.

## The honesty check

Each line of a resume or cover letter is tied to facts in your career record. Before you get a document:

- An automatic check stops the build if a line points to nothing, or uses a number your record doesn't contain.
- A review compares every line with its facts, looking for a bigger role, a changed number, an added result, or wording stronger than the fact.
- If you say yes when Claude offers a second reviewer, a fresh helper that never saw the drafting does that review.

## Searching several job sites at once

On your first search Claude may ask "Search several job boards at once? It's faster." If you say yes, it sends three to five helpers to different sites at the same time, then combines what they find and removes repeats. If your Claude can't start helpers, it searches one site at a time and the results are the same.

## The weekly check

Ask for one and Claude sets up a scheduled task. Each week it looks for openings posted in the last seven days, skips anything already in your tracker, adds the best new ones, and tells you what it found. It can't apply for anything or change your record. To stop it, say "Stop the weekly check."

## Using Claude Code instead

Copy the two folders in `skills/` into `~/.claude/skills/`. Then run `pip install python-docx`. LibreOffice is optional and adds PDF output. Without account documents, your files are kept in `~/jobseeker/`.

## Working on the skills

| Path | What it is |
|---|---|
| `skills/jobseeker-agent/SKILL.md` | Main instructions, plain-language rules and honesty rules |
| `skills/jobseeker-agent/references/` | One guide per stage, plus `storage.md`, `tracker-format.md`, `weekly-check.md` and the two briefs below |
| `references/scout-brief.md` | The prompt each parallel search helper gets |
| `references/review-brief.md` | The checklist for the honesty review |
| `skills/jobseeker-agent/scripts/` | `build_application.py` checks claims and builds documents. `merge_leads.py` combines search results |
| `skills/jobseeker-agent/assets/jobseeker-tracker.html` | The tracker page. Raise its version number when you change it, so existing users get the update |
| `skills/jobseeker-upskill/` | Gap analysis instructions and `analyze_gaps.py` |
| `skills/*/evals/` | Behavior tests: a prompt, input files for a made-up person, and statements a good answer must satisfy |
| `tests/` | Tests for the scripts |
| `dist/` | The built files people download |

`storage.md` and `tracker-format.md` exist in both skills, and the copies must match. The tracker page and `analyze_gaps.py` must count skill gaps the same way. Tests check both.

```
pip install -r requirements.txt
python -m unittest discover tests
python package.py
```

Run `package.py`, raise the version in `.claude-plugin/plugin.json`, and commit `dist/` whenever a skill changes, because the download links in this README point there. The behavior tests aren't run by `unittest`. Ask Claude to run them with its skill-creator skill, or use `claude plugin eval` in Claude Code.

Career records, plans, trackers and finished documents are ignored by git. Keep real personal details out of the tests and examples too.

Job boards in the media guide were last checked in December 2026.

## License

[MIT](LICENSE). You can use, change and share this freely, as long as you keep the license notice.
