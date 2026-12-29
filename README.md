# Media Career Agent

A Claude skill that works like a career agent for news producers and media people. It can:

1. **Remember your career.** It turns resumes and a short interview into a "career bank" of your work, education and activities.
2. **Plan your next move.** It suggests job titles you qualify for, markets to look in, and companies to watch.
3. **Find openings.** It searches industry job boards and employers' own sites, then ranks what it finds.
4. **Write applications.** Give it a job link or description and it writes a matching resume, cover letter or CV.

It won't apply for you or message anyone. You review and send everything yourself.

## Setup (about 5 minutes, on a computer)

You need a Claude account. Skills work on free and paid plans, though free plans have tighter usage limits.

**1. Turn on file creation.** At claude.ai, go to **Settings > Capabilities** and turn on **Code execution and file creation** (it may be called **Create and edit files**). Also make sure web search is on, because job searching needs it.

**2. Add the skill.** Go to **claude.ai/plugins**, click **Add**, then **Upload plugin**, and choose `media-career-agent.skill`. If your sidebar says **Customize** instead of Plugins, use **Customize > Skills > + > Create skill > Upload a skill**. Check that it's switched on.

If the `.skill` file is refused, rename it to end in `.zip` and try again.

**3. Create a project called "Job search".** This matters: files from one chat don't carry over to the next, and the project is where your career bank lives. Start all your job search chats inside it.

After setup, you can also use it from the Claude phone app.

## First session

Start a chat in the project, attach every resume you have (old ones too) and a PDF of your LinkedIn profile, then send:

> Build my career bank from these. Interview me to fill in the gaps.

Set aside 20 to 30 minutes. Details you think are too routine to mention are often the useful ones.

When it's done, Claude gives you a file called `career_bank.md`. **Download it and add it to your project's files.**

## Everyday use

| You want | Say something like |
|---|---|
| A plan | "Based on my career bank, what should I do next? I'm torn between staying in news and moving to corporate communications." |
| Openings | "Find jobs that match my target plan." |
| An application | "Write a resume and cover letter for this job: [link]" |
| An honest check | "Is this one worth applying to? [link]" |
| To add something | "Add to my bank: we won a regional Emmy for flood coverage and I was the line producer." |

## The one habit that matters

Whenever Claude gives you an updated file, delete the old version from your project and add the new one.

- `career_bank.md`: everything you've done
- `target_plan.md`: titles, markets and companies you're aiming for
- `job_tracker.md`: what you've found and applied to

## Good to know

- **Some job sites block Claude.** LinkedIn, Indeed and members-only boards often can't be read. Claude will give you a search to paste in yourself. If a job link won't open, paste the description text.
- **It won't make things up.** Resume claims must come from your bank, and the numbers are checked automatically. Still read every line before you send it.
- **Test your work sample links** in a private browser window, and make sure you're allowed to share the footage.
- **Keep private things out.** Don't add Social Security numbers, passwords, or confidential employer information.
- **Board details were checked in December 2026.** Confirm prices before paying for any membership.

## If something goes wrong

- **Claude ignores the skill:** check it's switched on, then say "Use the media-career-agent skill".
- **Claude doesn't remember you:** make sure you're in the project and `career_bank.md` is in its files, or attach it to the chat.
- **No Word or PDF file:** check the setting in step 1.

## Using Claude Code instead

Unzip the skill into `~/.claude/skills/` so that `~/.claude/skills/media-career-agent/SKILL.md` exists, then run `pip install python-docx`. LibreOffice is optional and adds PDF output. Your files are kept in `~/career/`.

Setup help from Anthropic: https://support.claude.com/en/articles/12512180-use-skills-in-claude

## Working on the skill

| Path | What it is |
|---|---|
| `skills/media-career-agent/SKILL.md` | Main instructions and honesty rules |
| `skills/media-career-agent/references/` | One guide per stage: career bank, career paths, job boards, application standards |
| `skills/media-career-agent/scripts/` | Checks claims against the bank, then builds the documents |
| `skills/media-career-agent/assets/` | Templates and examples |

```
pip install -r requirements.txt
python -m unittest discover tests
python package.py
```

`package.py` makes `dist/media-career-agent.skill`, the file to upload in step 2. To update an installed copy, open the skill at claude.ai/plugins and use its three-dot menu to upload a new version.

Career banks, plans, trackers and finished documents are ignored by git. Keep real personal details out of the tests and examples too.
