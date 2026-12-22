# Neural DNA

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-marstudio360-vibedna-journal-mcp-a6c8aa71/badge.svg)](https://www.tensorblock.co/mcp/servers/github-marstudio360-vibedna-journal-mcp-a6c8aa71)

**Memory for your AI.**

Neural DNA was called Journals DNA until version 1.6. Only the name changed: the tools, the folders and the settings are the same.

Your AI cannot skip your journal. Neural DNA gives every project one markdown journal (`<PROJECT>_JOURNAL.md`) that your AI reads before it acts and
writes to while it works. The next session, or another AI, picks up exactly where the last one stopped, and you can
share your work with anyone by sending the journal.

It runs on your machine. Your journals stay where they are, in plain markdown.

## New in 2.3.0

- **It shows as `neural-dna` in your AI app.** The MCP server was still called `journal` there. The tools keep their
  names (`journal_quick`, `journal_append` and the rest), so in Claude Code they are now `mcp__neural-dna__journal_quick`
  and so on. **Updating:** unzip, make the `.venv` and run `install_mod.py`. The old name keeps working: `journal`
  becomes a small stand-in that passes every call on, so your rules and habits do not break, and a permission you
  wrote for `mcp__journal__` is repeated for the new name. `old_name.py --report` shows what still uses the old name,
  and `install_mod.py --drop-old-name` takes it out when you want.
- **Faster check after each command.** When a command's output names something you already ruled on, the note comes
  sooner: each journal entry is read once and what was found is kept (`~/.journal/verdict_cuts.sqlite`). Same notes.
- **Faster search on big journals.** `journal_search` ranks first and reads the text only of what it shows. Same
  results, same order.
- **The first question on a new install finds your journals.** Reading a journal before anything had searched once
  answered "Journal not found".
- **Python 3.10 and 3.11 work in full.** On 3.10 step 1 failed: six of the pinned packages need 3.11, so 3.10 now gets
  its own pins. On both, the part of the mod that dates a quoted rule and shows the newer entry did not load, with no
  message. On 3.12 and newer nothing changes.

## New in 2.2.6

- **Fewer false "the owner already said" notes.** The title of a session's work entry that quotes the owner's go
  ("owner: yes to shipping it") is no longer shown as his word on the topic, and a to-do line or a line that waits
  for his verdict is no longer shown as a verdict.
- **A path that is only data in an inline script is not a read.** A file name written inside a script the AI runs
  inline counts only when the file exists, and the words inside such a script no longer call rule reminders.
  Nothing to set up; nothing else changed.

## New in 2.2.5

- **Fewer wrong "newer entry" pairings.** A newer entry is shown beside a quoted rule only when its title shares three
  words with the rule and one of them is rare; with two shared words most pairings were about something else.
- **A file named after a common word maps nothing.** make_x.py, ship_x.sh, site_x.py or bot.py no longer pull the
  card of every project with that word in its name. Nothing to set up; nothing else changed.

## New in 2.2.4

- **A quoted rule shows its own date.** 2.2.3 added the date of a rule's line to every stop and reminder. The line
  number saved with a rule drifts as the file grows, so the date could come from the line next to it. The rule is
  now found in its file by its text.
- **A behind Handoff lists at most 12 owner decisions.** When a journal's Handoff is older than its entries, the note
  that says so listed every owner decision written since; on a busy journal that was hundreds of lines in one note.
  Now the 12 newest, then a count of the rest. Nothing to set up; nothing else changed.

## New in 2.2.3

- **The brief stops repeating closed things.** The short brief at the top of a message is written by a cheap model;
  its lines are now checked against the journal before they are shown, with no AI: a line about something a newer
  entry closed is left out, one a newer owner decision replaced is marked "superseded", a live state from an earlier
  day ("offline", "blocked") is marked "unverified: read it live", and the newest lines come first.
- **Every quoted rule says how old it is.** When a rule stops a command or is reminded, it now carries the date of
  the line it comes from and, when that line is more than a week old and a newer entry in another journal is about
  the same thing, that entry beside it: where they disagree, the newer wins.
- **Fewer notes that only share words.** With no project known, the step notes no longer list entries that only
  share the step's words. Nothing to set up; nothing else changed.

## New in 2.2.2

- **Fewer wrong "ruled out before" notes.** That note could match a proposal to an entry of another project that only
  shared everyday words. Now a proposal line that names a product, a project or a company only matches a verdict
  that names one of them too (exact, no AI). And with the judge on, the alarm judge reads the note before it is
  said, like the other reply alarms: on the 18 notes our own copy had logged, it cancelled the 16 wrong ones and
  kept the 2 right ones on two runs. Nothing to set up; nothing else changed.

## New in 2.2.1

- **The installer says so when there is no keyboard.** `install_mod.py` with no flag, run by an AI in a shell that
  cannot answer its one question, used to end in a Python error. It now prints "No keyboard here, so nothing was
  changed" and how to go on (`--yes`, after you said yes to the list), and exits with code 1. Nothing else changed.

## New in 2.2.0

- **It learns from you by itself.** When your message corrects your AI or sets a direction ("always", "never", "I do
  not like", "it has to be") and your AI ends its turn without writing it down, the reply goes back once: save it,
  then say in one line that it is saved. No AI involved. What you said yesterday is in front of your AI tomorrow.
- **"Do we have X?" is answered from your journals.** Before your AI says no, it is shown what your journals record
  as shipped, built or approved about X; and a reply that says a thing does not exist, or offers to build one you
  already have, gets one correction line.
- **What you already ruled out stays ruled out.** A proposal of something your journals say was withdrawn or
  rejected gets a note with that entry.
- **A name you moved away from is flagged.** A reply that treats as current a service or product an entry title
  says was replaced gets a note.
- **Nothing is asked of you twice.** A reply that hands you a decision your own Decided card gives to someone else,
  or promises "from now on" without writing a rule, goes back once.

## New in 2.1.0

- **Your message reaches your AI sooner.** With the judge on, the questions the mod asks it before each message now
  start lean and run side by side instead of one after the other. On our own machine a message waited about 9.5 s
  for its map before and about 3 s now, with the same map.
- **Fewer false alarms.** The checks of a finished reply match words, so now and then they flagged an entry that only
  shared a word with the reply. With the judge on, it now reads each alarm before it is said and cancels the wrong
  ones. It runs after the reply is shown, so you wait nothing for it.
- **A thing you ask about keeps its map.** "Why is it not on X?" is a question about X: its map now comes with that
  message, and what you already decided about a thing you name always comes with it.
- **A map that is late says so.** If the map of a message cannot be made in time, your AI is told and looks it up,
  instead of answering without it.
- **Journal tools through a connector count.** A journal read or save made through a connector is now seen as one.

## New in 2.0.0

- **A new name.** Journals DNA is now Neural DNA: Memory for your AI. Only the name changed: the 35 tools, the folder
  layout, the plugin and every `JOURNAL_*` setting are the same, so an install that works today keeps working.
- **See your memory grow.** `growth.py` turns your journals into one live page: every dated entry is a dot, every
  journal a cluster, the decisions you kept are bright dots, and a line joins two journals that name each other.
- **The projects around a project.** The map your AI gets before it acts carries one more line, NEIGHBOURS: the
  journals around the one in play, why they are near (they name each other, they share a decision, they talk about
  the same things) and the newest entry of each.
- **"Done" has to be looked at.** A reply that says done, fixed or live right after a change nothing looked at goes
  back once for the one line that proves it. No AI involved. `JOURNAL_DONE_CHECK=off` turns it off.
- **Four moves to install: dry run, install, check, uninstall.** It adds, it never replaces: your rule files and
  your AI's own memory are listed and left exactly as they are.

## New in 1.6.0

- **A rules pack that is on by default, with no setup and no AI cost.** It stops once (the same call again passes):
  a secret written into a file or a commit, deletes that wipe a drive, your home or a whole project, losing unsaved
  git work (`git reset --hard` and the like, only when there is work to lose), `DROP` / `TRUNCATE` / `DELETE`
  without `WHERE`, a force push to main, overwriting your `.env` or key files. It waits for a yes in your latest
  message before publishing to production, spending money, or messaging customers and posting. Settings:
  `JOURNAL_DEFAULT_RULES=off`, `JOURNAL_DEFAULT_RULES_OFF=<rule,rule>`, `JOURNAL_MAIN_BRANCHES`, and your own
  `~/.journal/yes_patterns.txt`.
- **Three questions make it yours.** After the install your AI asks what costs you money, what must never go out
  without your yes, and your production branch and deploy command, and writes the answers as exact patterns
  (`starter_rules_interview.md`).
- **The journal brief on the first touch of any file in a project that has a journal**, no Brain map needed: the
  first folder above the file (up to your journal root) that holds 1 to 5 `*_JOURNAL.md` files is its project.
- **A running service or timer is never taken as proof**: the mod shows its newest incident or pause entry and says
  to check its log first.
- **BETA adapters for Codex, GitHub Copilot and Cursor** (`mod-adapters/`): the same journal brief through each app's
  hooks. Codex tested live; GitHub Copilot and Cursor tested with recorded hook payloads. In these apps the journals
  gate only delivers the brief; the other stops stay stops.

## What it does, in plain words

- **Journals your AI must read.** In Claude Code, the first time your AI touches a file of a project that has a
  journal (or a piece your Brain map names), the journals mod hands it that journal's brief with the call: the
  handoff, the current state, what is pending, what was decided, what exists, the rules and the newest entries. No
  extra turn, no skipping it. Codex, GitHub Copilot and Cursor get the same brief through BETA adapters.
- **Safe by default.** A rules pack written by us, on with no setup: leaked keys, wiping deletes, lost git work,
  destructive SQL, force push to main and overwritten `.env` files are stopped once; publishing, spending and
  messaging customers wait for your yes. No AI involved, nothing to pay.
- **A map before every change.** Before your AI edits a file, runs a command or briefs an agent, it sees a short map
  of that thing: which journal talks about it, who is working on it now, what was already decided, what already
  exists, the latest entries and what is still pending.
- **It warns when your AI repeats itself.** When the AI is about to build its own way of doing a job a tool you
  already have does, it is shown that tool. When a reply proposes something your journals already have a verdict
  on, or lists as pending something a journal says shipped, the AI is told so in its next turn.
- **It warns about stale status.** Lines that state something that changes (an account is active, a service is
  live, a balance) are marked "check live before repeating it" in the map. When the AI writes an entry that states
  such a status without saying how it was checked, the entry is still saved and the AI gets a warning.
- **Your rules, in your words.** Write your rules as dated lines in a rules journal (`RULES_JOURNAL.md` or any
  `*_RULES_JOURNAL.md`). When an action shares the words of a rule, the rule is shown next to it (with
  `JOURNAL_AI_CHECKS` on, the action also stops once).
  With the judge on, each rule about an exact pattern becomes a test written once, which then checks every command
  and file write for free; rules that need judgment are shown as a reminder next to the commands they are about.
- **Finds what you meant, in any language (optional).** A small model on your own processor gives every entry a
  meaning, so a question in other words or another language finds the entry that says the same thing. Your journals
  never leave your computer.
- **Old decisions never pass as current.** When a later entry replaced a decision, or states a different price or
  number for it, the decision is shown with that newer line first and your AI checks the live source and updates it.
- **It stops rebuilding what already exists.** Before your AI writes a new script or briefs an agent to build
  something a shipped entry already did, it is shown that entry (with `JOURNAL_AI_CHECKS` on, it is also stopped
  once).
- **Your decisions guard the reply (optional).** Each project gets an owner brief: your rules, what you already tried
  and lost, and the thread you approved. With the reply check on, each thing a reply proposes or states is checked
  against your journals: when it proposes again what you rejected or already did, states what a journal contradicts,
  or calls missing something that already exists, your AI writes a short correction right away.
- **Cheap by default.** No AI reads each command or edit unless you ask for it (`JOURNAL_AI_CHECKS`); the briefs,
  the default rules pack, your exact rule tests, the reminders, an optional guard against flooding a shared server and an optional guard
  that holds paid runs until you say yes cost nothing. The background rule compile is light: it starts only when a
  rule line changed, at the lowest priority.
- **Old rules carry their newer word.** A rule or decision older than a week is shown with the newer entry that
  changed it, so your AI never follows an outdated rule as current.
- **A calm status line.** Under your prompt: `Neural DNA · active`, and one plain sentence only when something
  real happens.
- **Opens in Obsidian.** One command builds a map of all your journals for Obsidian: a START HERE page, a table view
  of every journal, and a canvas by folder. New journals are born with Obsidian properties.

## What is inside

| Part | What it is |
|---|---|
| `server.py` | The MCP server (`neural-dna` in your AI app): 35 tools to read, search, write and keep journals (works with any MCP client) |
| `quickmap.py`, `quick_hook.py` | The quick map and the checks the mod runs (local, no network; no AI unless you switch the judge on) |
| `judge.py`, `owner_brief.py` | Optional: the judge (your `claude` command decides what is really relevant) and the owner brief of each project |
| `rulecompile.py`, `cmdguard.py` | Your rules as exact tests and reminders (written once by the judge, run with no AI), the shared server flood guard and the paid-run guard |
| `default_rules.py`, `default_rules.json` | The default rules pack: exact tests on by default, no AI, no setup |
| `starter_rules_interview.md` | The three questions your AI asks once to add your own money, outward and deploy rules |
| `nearestjournal.py`, `unitmap.py` | The journal of a file's own project folder, and the newest state entry of a service, timer or cron job |
| `adapters/`, `mod-adapters/` | BETA: the same mod for Codex, GitHub Copilot and Cursor (one folder per app with its hooks file and INSTALL.md) |
| `actioncheck.py`, `newest.py` | Optional AI check of each command, tool call and write (off by default), and "the newest word wins" before any stop |
| `modreport.py` | What the mod did and what it cost, from its own logs |
| `toolmap.py`, `tool_concepts.json` | "A tool already does this": matches an action to the tools and flows your journals list |
| `livecopy.py`, `ruledupes.py` | Warnings for a command on the wrong copy of a deployed folder, and for a rule written twice |
| `obsidian.py` | Builds the Obsidian map of your journals |
| `meaning.py`, `builtmap.py` | Search by meaning (optional, local model) and the "already built" check |
| `embed_server.py` | Optional: one shared embedding service on a team GPU machine |
| `mod/` | The journals mod, a Claude Code plugin |
| `old_name.py` | Keeps the server's old name, `journal`, answering after an update |
| `install_mod.py` | One command that installs the server and the mod in Claude Code, and undoes it |
| `examples/DEMO_PROJECT.md` | A small journal to try everything on (copy it as `DEMO_JOURNAL.md` into a test folder) |
| `BRAIN_MAP_TEMPLATE.md`, `RULES_TEMPLATE.md` | Copy-paste starting points |

## New in 1.5.0

- The first touch of a piece carries its journal brief instead of a stop: no extra turn.
- Your rules become exact tests, written once by the judge and run on every command and write with no AI; a broken
  rule stops the call once, the same call again passes. Judgment rules come back as reminders, once per session.
- No AI check of each call by default (`JOURNAL_AI_CHECKS=risky` or `all` to switch it on).
- The reply check reads what the reply proposes and states, and asks for a short correction, never a repeat.
- Nothing waits after a finished reply: the end-of-turn check gets 12 seconds at most.
- An optional flood guard for shared servers (`box_hosts.txt`), one setting for the model that decides stops
  (`JOURNAL_VERDICT_MODEL`), and `modreport.py` to see what the mod did and cost.
- An optional paid-run guard: what you list in `paid_patterns.txt` is stopped until your latest message says yes.
  Off without the file.
- The background rule compile is light by design: only a changed rule line starts it, at the lowest priority
  (`JOURNAL_AUTOCOMPILE=off` turns it off).
- Fix: a plain `RULES_JOURNAL.md` is read as rules.

## Install

One install sets up both parts: the journal server and the journals mod (the Claude Code plugin that makes your AI
read the journal before it acts). Full steps, written so you can hand the file to your AI, with every file the
installer writes and how to undo it: [INSTALL.md](INSTALL.md). Short version, from this folder:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt          # Windows: .venv\Scripts\pip install -r requirements.txt
.venv/bin/python install_mod.py --dry-run          # Windows: .venv\Scripts\python install_mod.py --dry-run
.venv/bin/python install_mod.py                    # Windows: .venv\Scripts\python install_mod.py
```

The dry run prints every change and writes nothing; the second command installs the server and the mod (two keys in
`~/.claude/settings.json`, backed up first, plus the server and plugin entries the `claude` command keeps). Then
restart Claude Code (close it and open a new session) and ask: `journal_quick("<a word from your project>")`.
To undo it all: `install_mod.py --uninstall`.

The mod is made for Claude Code; Codex, GitHub Copilot and Cursor can use the BETA adapters in `mod-adapters/`.
Other MCP clients can run `server.py` as a normal MCP server and get the 35 tools without the mod.

## The tools

| Group | Tools |
|---|---|
| Start and read | `journal_handoff_brief`, `journal_read` (line ranges), `journal_read_section`, `journal_list_sections`, `journal_list` |
| Find | `journal_quick`, `journal_search`, `journal_before_build`, `journal_recent_changes`, `journal_map` |
| Write | `journal_append`, `journal_update_section`, `journal_create`, `journal_decision_add`, `journal_capability_add` |
| Keep it true | `journal_verify` (re-run `check:` lines), `journal_audit`, `journal_contradictions`, `journal_overlap_check`, `journal_stats` |
| Setup | `journal_how_to`, `journal_index_refresh`, `journal_config_add_root`, `journal_install_rule`, `journal_get_claude_rule`, `journal_install_build_check`, `journal_backup_to_drive` |
| Store | `journal_pair`, `journal_market`, `journal_get`, `journal_library`, `journal_browse`, `journal_market_index`, `check_for_update`, `vibedna_info` |

## Open your journals in Obsidian

```bash
.venv/bin/python obsidian.py vault --root "<your projects folder>"            # dry run: lists what it would write
.venv/bin/python obsidian.py vault --root "<your projects folder>" --apply    # writes it
```

It writes `_obsidian/START HERE.md`, `_obsidian/Journals.base`, `_obsidian/Journals map.canvas` and a minimal
`.obsidian/` config in that folder, then you open the folder as a vault in Obsidian. Details in INSTALL.md.

## Your data

Everything is local: the journals are your files, the index lives in `~/.journal`. The quick map and the mod make no
network calls of their own: the optional search by meaning talks only to its service on your computer (or to your
team's embedding service when you set one), and the optional judge runs your own `claude` command on your plan. The
store tools (`journal_market`, `journal_get`, ...) and `check_for_update` talk to vibedna.ai only when you call them.
See [SECURITY.md](SECURITY.md).

Vibedna, vibedna.ai
