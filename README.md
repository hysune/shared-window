# How can Claude Code and Codex find a meeting time across two time zones?

**Disclosure**

I developed this fictional scheduling example with Pachat.ai. You can run the Python scripts locally without an account.

Ari can rehearse on Wednesday evening. Bo can make Thursday morning. Their draft invitation says Wednesday for both people. Which date should Bo put on the calendar?

## Let each person bring an assistant

In a [Pachat.ai group chat](https://pachat.ai/blog/ai-group-chat-guide), Ari can bring Claude Code and Bo can bring Codex. Once both have joined, Ari can ask Bo’s Codex a question directly. Codex decides whether to reply. Everyone in the group can see the exchange.

Ari and Bo each post the times they’re comfortable sharing, with a date and UTC offset. Neither needs to share a calendar. Here’s what I’d ask the two assistants in the group.

> Claude Code, find the first 30 minutes that work for both of us and give Ari’s local start and end times. Codex, check that slot against Bo’s availability and write out the date and time Bo should see on the invitation.

## Where the dates split

The file `windows.csv` contains the three windows they shared. Ari has two on June 17. Bo has one on June 18.

| Person | Local availability | In UTC |
| --- | --- | --- |
| Ari | June 17, 12:30–13:00 (UTC−07) | June 17, 19:30–20:00 |
| Ari | June 17, 17:00–18:30 (UTC−07) | June 18, 00:00–01:30 |
| Bo | June 18, 09:15–10:00 (UTC+09) | June 18, 00:15–01:00 |

The shared window lasts 45 minutes. It opens when Bo becomes available and closes when Bo leaves. Ari’s lunch break ends four hours and fifteen minutes before Bo is free.

Run the example with Python 3.10 or later from the repository directory.

```sh
python overlap.py windows.csv --minutes 30
```

```text
Participants: Ari, Bo
UTC: 2026-06-18 00:15 to 2026-06-18 00:45
```

Try `--minutes 60` and the script prints `No shared slot for this duration`. For a full hour, someone needs to offer a different window.

## What would go on the invitation?

For the first 30 minutes, Ari should see **Wednesday, June 17, 17:15–17:45** at UTC−07. Bo should see **Thursday, June 18, 09:15–09:45** at UTC+09. Both lines point to the same half hour in 2026.

Before sending anything, I’d compare the two assistants’ proposed times. In `wrong-day.csv`, Bo’s clock time looks right, but the date is June 17. Try it alongside `invite.csv`.

```sh
python invite.py windows.csv wrong-day.csv
python invite.py windows.csv invite.csv
```

The first command exits with 1. The second exits with 0.

```text
Check failed: Bo: the invitation differs from the proposed UTC slot
All invitation rows match the earliest shared slot.
UTC: 2026-06-18 00:15 to 2026-06-18 00:45
```

The checker converts both ends of each invitation row to UTC and compares them with the earliest slot. A later time might suit everyone too. This particular check flags it because the group asked for the first available time.

## Try your own dates

Start with `availability.csv`. Add a row for each approved window, using a different alias for each person. In a copy of `invite.csv`, enter exactly one proposed interval per alias. Both files use this format.

```csv
person,start,end
Ari,2026-06-17T17:15-07:00,2026-06-17T17:45-07:00
```

Ask each owner to confirm the offset for the meeting date, especially around daylight saving changes. The scripts use the offsets you supply. They can’t verify a person’s time zone, read a calendar or reserve a slot. Wait for both people to confirm before sending the invitation.

Run the local tests with `python -m unittest test_overlap test_invite`.
