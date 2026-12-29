# Weekly check for new openings

Offer this once, after a search the user found useful: "Want me to check for new openings every week and tell you what's new?" Make it a tap-to-answer question if you can.

## Before setting it up

- **A scheduling tool.** If the session has none, say you can't set this up here and leave it.
- **In their account, not in files.** A scheduled check starts in a fresh conversation and cannot see files from this one. The career record, plan and tracker must all be in the user's account (see `storage.md`). If they are files, explain that and offer to move them.
- **Day, time and time zone.** Ask, suggesting Monday morning.
- **Only one.** If a task named "Jobseeker weekly check" already exists, update it instead of adding another.

## The task

Create a scheduled task named "Jobseeker weekly check" with this prompt, unchanged apart from the user's choices. It has to stand alone, because the scheduled run remembers nothing from this conversation.

```
Use the jobseeker-agent skill. This is an unattended weekly check. Nobody is here to answer questions, so do not ask any.

1. In my account, find the document titled "Jobseeker plan" and the page titled "Jobseeker tracker", whose data holds my jobs and my career record. If either is missing, stop and tell me.
2. Search for openings posted in the last 7 days that match the plan. Search one source at a time.
3. Skip any job already in the tracker.
4. Add up to five of the best new matches to the tracker's data as shortlisted, with their requirements. Do not change the page itself or any job already there.
5. Tell me the new matches, each with a one-line reason and a link, and any job sites you could not read. If there is nothing new, say so in one line.

Do not apply for anything, send messages, create accounts, or change the career record or the plan.
```

## After creating it

Tell the user, in plain words:

- the day and time it runs
- that each check shows up as its own conversation
- whether the checks can run without their approval, as the scheduling tool reports it
- how to stop it: ask you to stop the weekly check, or turn it off where they manage scheduled tasks
