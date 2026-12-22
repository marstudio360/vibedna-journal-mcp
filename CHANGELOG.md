# Changelog

## 2.3.0 (2026-12-22)

Built on 2.2.6 with the same pinned dependencies (Python 3.10 gets its own). Run `install_mod.py` from the new folder once.

- **The MCP server is `neural-dna`** (it was `journal`): FastMCP name, `install_mod.py`, the docs. Tool names, the
  folder, `~/.journal`, the plugin id `journals@journals-dna` and the settings keys are the same. The server now also
  reports this package's version when an app connects (it reported the mcp library's).
- **`old_name.py`** (new, standard library only): what the name `journal` runs after an update. It lists the same
  tools from a kept list, starts `server.py` on the first call, passes messages both ways, closes it after ten quiet
  minutes (`JOURNAL_OLD_NAME_IDLE_S`), and logs the tool name of each call (`--report`).
- **`install_mod.py`**: an entry that runs a copy of this tool is moved to this folder with its own env (before, it
  had to be removed by hand); permissions for `mcp__journal__` are repeated for `mcp__neural-dna__`; a failed step puts
  the old entry back; `--check` and `--uninstall` know both names; `--drop-old-name`; an update records its version.
- **The mod** reads both names, and the name a connector gives them (`local_journal_`, `local_neuraldna_`).
- **`quickmap.output_check`**: `_named_verdicts` replaces the per-name re-reading of up to 300 whole entries; what is cut
  from an entry is kept by the hash of its text. The same 60 real command outputs over 4,246 entries gave the same 60
  answers: 70 s before, 26 s with nothing kept yet, 8 s after.
- **`server._entry_search`**: rank first, then path, heading and snippet only for the rows shown. 100 real searches over
  the same entries gave the same 100 lists: 0.61 s each before (median), 0.05 s now.
- **`server._resolve`**: with an empty index it builds it once before it says a journal is not found (`journal_read` or
  `journal_handoff_brief` as the very first call of a new install).
- With the Vibedna Connector app on the computer, a new install registers the old name too: the app looks for this
  tool by it.
- **`journal_install_rule(scope="project")`** writes to the folder of the chat that asked when one shared copy of the
  server works for several chats (`params._meta.vibedna_folder`, sent by the Vibedna Connector app).
- **`requirements.txt`**: six pins ask for Python 3.11, so `pip install -r` failed on 3.10, which the docs name as
  enough. They carry a version marker now, with the newest version that runs on 3.10 beside each. Full suite passed on
  3.10 and 3.12.
- **`fresh.py`** used f-string syntax that only Python 3.12 reads, so on 3.10 and 3.11 it did not load and rule dates and
  newer-entry notes were missing. A test now reads every file as Python 3.10.

## 2.2.6 (2026-12-02)

Built on 2.2.5 with the same pinned dependencies. Nothing to set up again.

- **`quickmap._verdicts`**: an owner sentence that is the title of a work entry ([ship], [fix], [build], [verified],
  [measured]... as the tag or as "[ship:<tag>]" in the title) is not marked as the owner's; `_AWAIT_VERDICT` also
  matches "waits for the owner verdict" and to-do lines ("STILL OPEN ... the owner's verdict on ...").
- **`quick_hook.read_turn`**: a path inside a heredoc body counts as a read only when it exists on disk.
- **`cmdguard.reminder_note`**: a heredoc body does not call reminders (replay of 276 real commands: 568 hits to
  451, 45 rules to 37); each reminder event now logs its rules and the command, so reminders can be counted.

## 2.2.5 (2026-12-02)

Built on 2.2.4 with the same pinned dependencies. Nothing to set up again.

- **`fresh._newer_entry`**: three shared title words, one in under 1.25 % of the entries. Replayed on 283 quoted
  rules of a real install: pairings fell from 29 (about 3 in 14 right) to 6 (3 right); the note now says the entry
  "may be" about the same thing.
- **`quickmap` file maps**: a journal counts as the file's own only through a word in at most 30 % of the journals
  (make, ship, site and bot are in more than half).

## 2.2.4 (2026-12-02)

Built on 2.2.3 with the same pinned dependencies. Nothing to set up again.

- **`fresh.rule_note`**: the quoted rule's line is found by its text (the given line, then the nearest line that holds
  it); the line number saved at compile time drifts as the file grows. In one real install 253 of 260 quoted rules
  pointed one or more lines off; by text all 302 compiled rules are found. A rule whose text is gone gets no note.
- **`server._behind_note`**: owner entries written after the Handoff are capped at the 12 newest (they were
  uncapped; one real journal pasted 240 lines into every note that named it); the rest are counted.

## 2.2.3 (2026-12-02)

Built on 2.2.2 with the same pinned dependencies. Nothing to set up again.

- **`fresh.py` (new), the brief** (`owner_brief.lines_for`): the model's lines pass `fresh.brief_lines` before they
  are shown. An OPEN line is dropped when a strictly later entry closes it (a close tag or closing words in its title)
  and shares enough rare words with it, title included; marked superseded when a later owner decision on the same
  thing exists; marked unverified when it states a live state from an earlier day. Newest first within each kind.
  Dates written month first ("[12/02]") are read as the most recent real date. Replayed on 1,146 real brief lines of
  our own copy: 2 dropped (both right), 1 superseded (right), 43 marked unverified. Cached per journal and day, ~1 ms.
- **Quoted rules** (`quick_hook` stops, `cmdguard` reminders): `fresh.rule_note` adds the date of the source line and,
  past a week, the newest entry of another journal whose title shares two rare words with the rule. ~90 ms, only
  when a stop or a new reminder is shown.
- **Noise** (`quickmap` step notes, `neighbours`): no plain entry matches without a known project; path-flattened
  copies of a journal are not listed as its neighbours.

## 2.2.2 (2026-11-20)

Built on 2.2.1 with the same pinned dependencies. Nothing to set up again.

- **The verdict check** (`verdictprobe.py`): a proposal line that names a product, a project or a company only
  matches a ruled-out sentence whose journal, entry title or line names one of them too. Of the 18 notes our own copy
  had logged, 7 fell here, all wrong ones; the case the check was built for names no product and is found as before.
- **The alarm judge** (`alarmjudge.py`, only with the judge on): the "ruled out before" note is read by the judge in
  the same round as the other reply alarms, as its own kind of case ("a proposal of something already ruled out").
  On those 18 logged pairs the verdict model cancelled 16 of 16 wrong notes and kept 2 of 2 right ones on two runs.
  It runs after the reply is shown, so nobody waits for it. Without a judge the note is said as before.

## 2.2.1 (2026-11-20)

Built on 2.2.0 with the same pinned dependencies. Nothing to set up again.

- `install_mod.py` with no flag in a shell with no keyboard (how an AI runs it) ended in a Python traceback at
  "Apply these changes? [y/N]". It now prints one line (nothing was changed; run it again with `--yes` after the
  person says yes) and exits 1. Found by running the installer that way on a Linux server.

## 2.2.0 (2026-11-20)

Built on 2.1.0 with the same pinned dependencies. Nothing to set up again. Five exact checks (no AI) that our own
copy ran since mid November are now in the package:

- **The learn check** (`owner_calls.py`, new): the owner's message corrects or sets a direction and no entry tagged
  as his was written that turn: the reply goes back once so it is saved. About 20 ms on a direction, nothing on a
  plain message. `JOURNAL_OWNER_LEARN=off`.
- **The owner calls check** (same file): a reply that hands the owner a decision one of his Decided cards gives to
  someone else, or promises "from now on" with no rule written, goes back once. `JOURNAL_OWNER_CALLS=off`.
- **The exists check** (`existsprobe.py`, new): "do we have X?" gets what the journals record as shipped, built or
  approved; a reply that says a thing does not exist, or offers to build it, gets one correction line. A long
  message is probed only on the sentences that ask (a pasted brief once made every word a topic and the map of that
  message arrived too late). `JOURNAL_EXISTS_PROBE=off` for the part on the message.
- **The verdict check** (`verdictprobe.py`, new): a proposal of something the journals ruled out gets a note.
- **The moved-names check** (`quickmap.py`): a name an entry title says was moved away from or replaced gets a
  note; words quoted inside a title are not a move, and "another" is not a place. The alarm judge reads it too.
- A quoted line of copy shown for approval is not read as a promise (quotes up to 400 characters).

## 2.1.0 (2026-11-20)

Built on 2.0.0 with the same pinned dependencies. Nothing to set up again: the 35 tools, the plugin and every
`JOURNAL_*` setting are the same.

- **A lean start for the judge** (`judge.py`): every judge call passes four documented settings of the `claude`
  command that switch off its side work at start. Measured on one machine, six calls each way: 3.5 s a call before,
  2.1 s after, every call answered. `JOURNAL_JUDGE_LEAN=off` goes back.
- **The owner brief's judge call runs alongside** (`quickmap.py`): it starts with the prompt map and is collected at
  the end; with two projects in play the two calls go side by side. Measured on one real session, three messages each
  way: 8.7, 10.2 and 9.6 s before; 3.1, 3.0 and 3.3 s after; the same map.
- **The alarm judge** (`alarmjudge.py`, new; only with the judge on): reads each alarm of the background reply check
  before it is said and cancels the ones that are not about the same thing as the reply. On a fixed exam of 17 real
  alarms it cancelled the 10 false ones and kept the 7 right ones on two runs out of three, and kept 6 of the 7 on the
  third. Verdicts are logged in `~/.journal/alarm_judge_log.jsonl`. `JOURNAL_ALARM_JUDGE=off` turns it off.
- **A name asked about in a question keeps its map**, and the Decided cards that name a thing the message names go
  with the message even when the relevance filter drops the rest of that thing's map.
- **No silent cut** (the mod): a prompt map that is cut at its time limit tells the session so.
- **Journal tools through a connector** are read as journal tools by the hook and the mod.
- **Fix:** an entry tagged incident, mod-miss, miss, bug, brainstorm, idea, plan or todo never counts as a ship.
- **Fix:** the test "the ship entry itself says this thing is not done" had lost its pattern to another one of the
  same name defined later in the file; it has its own name again.

## 2.0.0 (2026-11-15)

Journals DNA is now **Neural DNA: Memory for your AI.** Only the name changed: the 35 tools, the server name, the
plugin (`journals@journals-dna`), the folder layout and every `JOURNAL_*` setting are the same, so an install that
works today keeps working. Built on 1.6.3 with the same pinned dependencies.

- **The memory map** (`growth.py`, `growth_page.html`): one page made from your journals. Every dated entry is a dot,
  every journal a cluster, decisions kept are bright dots, a line joins two journals that name each other. It plays
  how your memory grew, then stays live (`--serve <port>`, this computer only). `--hide-names` and `--demo-names`
  make a page with no journal name and no entry title, for showing to other people.
- **NEIGHBOURS in the quick map** (`neighbours.py`): the journals around the one in play and why (they name each
  other, they share a decision, they talk about the same things), with the newest entry of each. The list is written
  by `growth.py` on every build; with no list there is no line.
- **The done check** (`donecheck.py`, no AI): a reply that says done, fixed or live (English or Spanish) right after
  a change nothing looked at goes back once for the one line that proves it. Replayed on 1,533 real turns it sent
  back 26 (1.7%). `JOURNAL_DONE_CHECK=off` turns it off; stops are kept in `~/.journal/done_check_log.jsonl`.
- **The installer** has four moves: `--dry-run`, install, `--check` (new) and `--uninstall`. It lists your own rule
  files and your AI's memory and leaves them exactly as they are: it adds, it never replaces. The dry run now prints
  the whole footprint: every change, every hook with what it reads and what it can do, and the one command that
  removes it all. INSTALL.md opens with the same block.
- **`MANIFEST.sha256`**: the SHA-256 of every file of the package; `install_mod.py --check` compares them.
- **Fix (Windows):** the installer runs the `claude` command by its full path and reads its output as UTF-8. By its
  bare name a `claude.cmd` was not found, so the three Claude Code steps, the check and the uninstall failed.
- **Fix:** an older `journal` server entry in a `.mcp.json` or in `~/.claude.json` that would run instead of this
  version is now named by the dry run, the install and the check, with how to remove it; so is a `JOURNAL_ROOTS` or
  `JOURNAL_HOME` set only in a server entry, which the mod's hooks cannot see.
- The invented names of `--demo-names` no longer include a real platform's name.
- The mod's Stop hook now passes the session transcript path to the hook (the done check reads it).
- **Fix:** stray files at the top of the system temp folder (a `server.py` next to an `INSTALL.md`) no longer make
  every command run under it look like work on a tool's own source, which kept the tools map silent there.

## 1.6.3 (2026-11-12)

Fewer false stops: a remote command followed by redirections (for example `ssh host '...' < /dev/null`)
is now opened and checked command by command. Before, the safety rules read the whole remote script as one
command, so deleting a temp folder there could be reported as deleting every folder named later in the line.
A real wipe sent through ssh still stops. Same pinned dependencies as 1.6.2.

## 1.6.2 (2026-11-11)

The mod's logs never keep secrets. Commands written to `action_check_log.jsonl`, `action_recent.json` and
`mod_events.jsonl` (in your journal home) now have keys, tokens, passwords, auth headers and credentials in
URLs replaced by `<redacted>` before they are saved. Before this, a command that carried a key kept it in
the log in plain text. If you used an earlier version, delete those three files or search them for keys;
nothing else changes. Same pinned dependencies as 1.6.1.

## 1.6.1 (2026-11-11)

Same code as 1.6.0. Every dependency is now pinned to an exact, tested version (mcp 1.30.0 and the 28 packages it pulls in), so every install gets exactly what the full test suite passed with. `requirements.txt` lists them; the install steps are unchanged.

## 1.6.0 (2026-11-10)

Journals DNA: safe by default with no setup, the journal brief in any project that has a journal, and BETA adapters
for Codex, GitHub Copilot and Cursor.

**A default rules pack, on with no setup (`default_rules.py`, `default_rules.json`)**
- Exact tests, no AI, no judge, nothing to pay. Stopped once (the same call again passes): a secret written into a
  file, a commit message or a post (API keys and tokens of the common services, private key blocks, a service role
  key, `password = "..."` literals in code; real `.env` files are skipped, `.env.example` is not); `rm -rf` of a
  drive, the home folder, a whole project, a system folder or a sibling folder (build output and caches pass); `git
  reset --hard`, `checkout -- .`, `restore .`, `checkout -f` and `clean -f` only when `git status` or `git clean -n`
  shows work to lose; `DROP TABLE` / `DATABASE` / `SCHEMA`, `TRUNCATE`, `DELETE` without `WHERE` and `dropdb` inside a
  database client; a force push to `main` or `master` (`JOURNAL_MAIN_BRANCHES`), the current branch read when the
  push names none; writing, removing, copying over or redirecting into an existing `.env`, `credentials.json`,
  `id_rsa`, `*.pem` or `*.key`.
- Waiting for a yes in your latest message (a plain retry does not pass): publishing to production (`vercel` and
  `netlify` production deploys, `npm` / `pnpm` / `yarn publish`, `twine upload` outside TestPyPI, `poetry` / `uv` /
  `cargo publish`, `gem push`, `gh release create` without `--draft`, `firebase deploy`, `fly deploy`, `git push
  heroku`); spending (a POST to the Stripe API outside test keys, an ads budget or activation change, a cloud VM or
  GPU create); messaging and posting (`sendmail`, `mail -s`, `swaks`, `Send-MailMessage`, the common email APIs,
  social network posts and messages, SMS); and your own list in `~/.journal/yes_patterns.txt`.
- One stop per call: when one of your own exact rule tests already stops a command, the pack stays quiet.
- Measured before release: 444 normal commands and writes in the worst state (a dirty repository, on main, every
  file present) gave no stop; 135 bad ones were all caught; about 5,000 real commands of a busy machine gave no stop
  with a clean repository. Well under a millisecond per normal command.
- `JOURNAL_DEFAULT_RULES=off` turns it off, `JOURNAL_DEFAULT_RULES_OFF=secrets,force_push,...` single rules.
  `python default_rules.py "<command>"` shows what the pack says about a command.

**Three questions make it yours (`starter_rules_interview.md`)**
- After the install your AI asks what costs you money, what must never go out without your yes, and your production
  branch and deploy command, and writes each answer as a dated rule line plus, for an exact command, one pattern in
  `paid_patterns.txt` or `yes_patterns.txt` (or `JOURNAL_MAIN_BRANCHES`). Checked exactly on every command, for free.

**The journal brief in any project that has a journal (`nearestjournal.py`)**
- The first touch of a file no Brain map row names now carries the brief of the journal in its own project folder:
  from the file's folder up to its journal root, the first folder with 1 to 5 journals decides (more is a workspace
  of many projects and maps nothing; a root counts only when it holds exactly one journal; a folder of many tools
  cuts the walk when the tool is not named in the journal). Once per session, the same memory reads use. A Brain map
  row still goes first.

**A running service or timer is never proof (`unitmap.py`)**
- A systemd service, timer, socket or path unit, `systemctl` / `journalctl -u` targets and the scripts of cron lines,
  named in a command or in its output, get the newest incident, pause, kill-switch or resume entry that names them,
  their Brain map piece, and the line "A running timer is not proof the job works: check its log first". Once per
  session per unit, no AI. The output note is one JSON document now (it could be two before).

**BETA adapters for Codex, GitHub Copilot and Cursor (`adapters/`, `mod-adapters/`)**
- `quick_hook.py --app codex|copilot|cursor` turns each app's hook payload into the call the mod already handles and
  answers in the app's own shape; a crash answers "nothing to say", never a block. Codex: `apply_patch` becomes one
  edit per file. GitHub Copilot: no text can be added before a tool, so the brief rides right after it.
  Cursor: native `additional_context`.
- Codex tested live (the hooks run, the model follows the brief); GitHub Copilot and Cursor tested with recorded hook
  payloads only. In these apps the journals gate only delivers the brief (`JOURNAL_GATE_<APP>=note`, the default);
  the default rules pack, your exact rule tests, the paid-run and the server flood guards stay stops.

**Fixed**
- A short message (under 3 characters, like "ok") now counts as your latest message: an older "yes" could otherwise
  still open the paid-run guard or the yes-gated default rules.

## 1.5.0 (2026-11-06)

Journals DNA: your AI gets the memory with the call instead of a stop, your rules check every command for free, and
nothing waits after a reply.

**The journal brief comes with the call**
- The first touch of a piece your Brain map names (an edit, a command, a read) carries that piece's journal brief:
  Handoff, current state, pending, decided, already exists and rules sections, plus the six newest entry headings,
  read straight from the file (about 20 ms). The call goes through and the brief counts as the session's read of
  that journal. Only when the journal file is missing is the touch stopped until it is read, as before.

**Your rules as exact tests and reminders (`rulecompile.py`, needs the judge)**
- The judge reads each of your rules once (15 per call). A rule about an exact pattern in a command or in written
  text becomes a test, kept only when it catches its own examples of breaking the rule and passes its examples of
  doing it right (and, when the data is there, stops almost none of your real commands and none of your own repos'
  text by mistake). Write tests can be limited to some files (for example customer pages only); paths and addresses
  inside written text are never judged as words.
- The tests run on every command and file write with no AI. A break is stopped once with the rule and the right way;
  the same call again within 30 minutes passes, and then no other check stops it a second time.
- Rules that need judgment can get a reminder pattern: the rule is shown next to the commands it is about, once per
  session per rule, never as a stop.
- New or changed rules compile in the background after your next message (one at a time, no visible window). It is
  light by design: only a change in the rule LINES starts it (a hash in `rules_hash.txt`; a new dated entry in a
  rules journal starts nothing), it runs at the lowest priority (idle on Windows, `nice 19` elsewhere), and a run
  with nothing new reads no log, no repo and asks no judge; your repos are read only when a new write test needs
  its proof. `JOURNAL_AUTOCOMPILE=off` turns it off. With the judge off nothing is compiled and nothing is spent.
- Rules come from `OWNER_SAID_JOURNAL.md`, `RULES_JOURNAL.md` and any `*_RULES_JOURNAL.md`, plus the files you list
  in `JOURNAL_RULE_FILES` (for example your `CLAUDE.md`). Nothing else is read as a rule.

**Cheaper by default**
- The AI check of each command, MCP tool call and file write (`actioncheck.py`) is off. `JOURNAL_AI_CHECKS=risky`
  checks the risky ones (servers, deletes, deploys, money, keys, messages, posts), `all` checks every call. With it
  off, the "a tool already does this" list and the map of what you are about to do are notes, never stops.
- With the judge on, what stays: the cheap picks of the journal lines that fit your message, and the end-of-turn
  reply check (with `JOURNAL_REPLY_GATE=on`).
- `JOURNAL_VERDICT_MODEL`: the model that decides every stop, apart from the quick picks. Unset, stops use the
  `claude` command's own default model and never fall back to the quick or strong model (a small model deciding
  stops stopped 93 to 97% of what it read in our measurements). No model name is built in.
- Every judge call is logged with its tokens and cost (`~/.journal/judge_usage.jsonl`); `judge.py spend [hours]`
  totals them by check. `modreport.py [hours]` adds the briefs handed over, the exact stops, the judge stops and the
  replies sent back (`~/.journal/mod_events.jsonl` and the checks' own logs).

**The reply check reads what the reply proposes and states**
- The end-of-turn check lists up to five proposals and claims of the reply, searches your journals for each (by
  meaning when the search by meaning is set up), adds the "already exists" lines and tool sheets about them, and two
  verdicts decide at once (either counts). A wrong item gets a short correction from your AI in your language, never
  the whole reply again.
- The newest word wins before any stop (`newest.py`): lines written after the one a stop rests on, about the same
  piece, are found by meaning, and a stop they lift falls. Your messages of the session, in order, go with it.
- When the search by meaning is set up but does not answer, the reply is not passed as checked: your AI is told it
  was not checked.

**Nothing waits after a finished reply**
- The end-of-turn check gets 12 seconds at most (past that the reply goes out unchecked); the note for the next turn
  runs in the background. A command's check gets 45 seconds.

**A server flood guard (`cmdguard.py`, optional)**
- List your shared servers in `box_hosts.txt` in the journal home (or `JOURNAL_BOX_HOSTS`): the 7th ssh, scp, sftp
  or rsync call to them within 60 seconds, across all sessions on the computer, is stopped once; the same call again
  passes. Nothing is counted without the list.

**A paid-run guard (`cmdguard.py`, optional)**
- List what spends money in `paid_patterns.txt` in the journal home, one regular expression per line: a command or
  MCP tool call that matches is stopped until your latest message says yes (`yes`, `go ahead`, `do it`, `approved`,
  plus your own words in `JOURNAL_APPROVAL_WORDS`); a plain retry does not pass. Only the parts of a command that
  run something are matched: reading or searching a paid name (`grep`, `cat`, `ls`...) never asks. Nothing ships in
  the list and nothing is checked without the file.

**Also**
- The mod can start a command of yours at each new session (`JOURNAL_ON_SESSION_START`, a JSON array, never waited
  for). Unset by default.
- The search by meaning stays off until `meaning.py build` ran (or `JOURNAL_MEANING_URL` is set): no service is
  started on a computer that does not have it.
- An edit of an existing file no longer runs the "a tool already does this" check (new files, commands and agent
  briefs still do), and a file's map is not run again for 30 minutes in the same session once it let the edit
  through.
- Fix: a plain `RULES_JOURNAL.md` (the name `RULES_TEMPLATE.md` suggests) is read as rules; 1.4.0 read only
  `OWNER_SAID_JOURNAL.md` and names ending in `_RULES_JOURNAL.md`.

## 1.4.0 (2026-11-03)

Journals DNA: your AI keeps your decisions in mind when it answers, not only when it edits, and it stops quoting old
rules as if they were current.

**A calm status line**
- Under your prompt the mod shows `Journals DNA · active`, reset at every message, and one plain sentence only when
  something real happens: reading your notes first, using a tool you already have, found what you already decided,
  saved to your journal, fixing a reply that went against your notes. The AI still gets the full reasons.

**Newer word on old rules**
- When the map shows a rule, decision or correction older than a week, a search by meaning looks for newer entries
  and the judge says which one changes it; that one is shown right under it as `NEWER WORD`.
- Cards in the map and in `journal_search` carry the newest state-changing entry about the same thing, and a card
  that says "not deployed" while a later ship entry says deployed is flagged.

**The reply check against your own decisions (opt in)**
- Each project gets an owner brief (`owner_brief.py`): your rules, what was already tried and lost, and the open
  thread you approved. It is shown first in the map of your message.
- With `JOURNAL_REPLY_GATE=on` and the judge on, the finished reply is checked before the turn ends; a reply that
  proposes again what you rejected, or contradicts the sheet of one of your tools, is sent back for a rewrite. A
  break counts only with the reply's own words quoted.

**Judged manual hints**
- `journal_append` points a lesson at a section of one of your refined manuals only when the judge agrees a reader
  of that manual needs it (similarity alone pointed unrelated fixes at manuals).

**Also**
- Your own tools in `tools.json` (or `JOURNAL_TOOLS_FILE`): a message that names one carries what it does today.
  Empty by default.
- The judge (`judge.py`) is your `claude` command, off by default (`JOURNAL_JUDGE=on`); without it the checks fall
  back to the word and meaning rules of 1.3.0. No model name is built in: it uses the command's default unless you set one.
- Exact identifiers (an IP, host:port, @account, a hex id, a version) are searched as written first.
- A journal read in the last 30 minutes opens its gate, whatever message it was read in; a guard named after a piece
  (`shop-gate`) is not the piece; shouting in capitals is not read as names; a name you say you do not want is left
  out of the meaning search.
- Reading a journal file by hand gets a short note naming the journal tool call that does it in one step.

## 1.3.0 (2026-11-01)

Journals DNA: your AI finds what your journals mean, not only the words you used, and it never repeats an old
decision as if it were still true.

**Search by meaning (optional)**
- Every journal entry gets one meaning vector from a small multilingual model that runs on your computer's processor
  (no GPU, no account, your journals never leave your machine). A question in other words or in another language
  finds the entry that says the same thing. `journal_search`, `journal_quick` and the map show these as
  "SAME MEANING" lines first, mixed with the word search by rank.
- Turn it on with `pip install fastembed numpy` and `python meaning.py build`. Without it everything works as before
  with word search. One small background service holds the model (one copy at most, one indexer at a time).
- Teams with a GPU machine can run `embed_server.py` on a private address and point every computer at it with
  `JOURNAL_MEANING_URL` (a bigger model, better results); the index remembers which model made its vectors.

**It stops rebuilding what already exists**
- "Already built": when your AI is about to write a new script, or launch an agent to build something, whose job a
  `[ship]`, `[feature]` or `[build]` entry already did, it is shown that entry and the scripts it names, and stopped
  once. Found by meaning, no cards to write by hand.

**Old decisions never pass as current**
- A `## Decided` card that a later decision replaced is shown with "CHANGED LATER" and the newer sentence first.
- A card whose price or number a later entry states differently (for example a card says $99 and later entries say
  $27) is shown with "NEWER VALUE": the latest entry wins, your AI checks the live source and marks the old card
  SUPERSEDED in the same turn. Cards that list many prices are left alone (a new number there is usually another item).

**Big journals stay fast**
- `obsidian.py archive`: moves the older months of a big journal into one file per month, in two separate runs
  (write with backup and manifest, then a verified trim that keeps anything appended in between).

## 1.2.0 (2026-10-30)

Journals DNA: your AI cannot skip your journal. Everything since 1.0.6, in plain words.

**Your AI reads before it acts**
- New: the journals mod, a Claude Code plugin, installed with one command (`install_mod.py`, with `--dry-run` and
  `--uninstall`). It also registers the journal server in Claude Code.
- Before an edit, a command that writes, or an agent launch, your AI sees the map of what it is about to touch. The
  first touch of a piece named in a `## Brain map` table stays stopped until that piece's journal was really read in
  the session; a plain retry does not pass.
- New tool `journal_quick` and `server.py --quick <word or file>`: for any word, file or topic, its journals, its
  Brain map row (who is on it now, what to read first), decisions, what already exists, the latest entries and
  what is pending.
- "A tool already does this": when your AI is about to write or run its own script for a job one of your tools
  does, it is shown that tool and stopped once.
- Your rules: dated lines in any `RULES_JOURNAL.md`, `*_RULES_JOURNAL.md` or `OWNER_SAID_JOURNAL.md` are shown when
  an action shares their words, and stop once. Writing a rule that is already there gets a warning.
- A command on a folder that the journals say is an old twin of the live copy is stopped once.

**It catches repeats and stale status**
- The map marks lines that state something that changes (active, live, paused, a balance, a count) with "check
  live before repeating it" and how to check it.
- `journal_append` warns (the entry is still written) when an entry states an outside status without saying how
  and when it was checked.
- After each reply, if your AI listed as pending something a journal says shipped, or proposed something your
  journals already have a verdict on, it is told so in its next turn (never drawn in your chat).
- Names in a command's output that your journals already ruled on come back as a short note.
- When a newer entry says a piece was replaced, the map shows that first.

**Less noise**
- A piece's map shows once per session, not on every file of it. Background task notices and agent reports are
  not treated as your messages. Launching an agent is never stopped (its map rides along as context). Git
  bookkeeping (add, commit, status, log) gets no map. Throwaway git worktrees (`-wt-` folders), test fixtures and
  files a website serves are not indexed.

**Obsidian**
- New `obsidian.py vault`: START HERE page, a table view of every journal, and a canvas map by folder, plus a
  minimal `.obsidian` config. `obsidian.py add-frontmatter` gives older journals Obsidian properties (dry run by
  default).
- New journals are born with Obsidian properties; reads, search and appends handle them, and appends keep
  `updated` and `entries` current with an atomic write.

**More tools and easier calls**
- New tools: `journal_verify` (re-run `check:` lines under a claim), `journal_audit`, `journal_contradictions`,
  `journal_map`. 35 tools in all.
- Journal tools take the journal as `name_or_path`, `project`, `journal`, `name` or `path`; a missing argument gives
  one plain line with an example.
- `journal_read` reads line ranges (`offset`/`limit` or `start_line`/`end_line`); `journal_list_sections` pages and
  filters long journals; `journal_search` returns the best entries of each journal.
- An append to a read-only journal is queued in an outbox file instead of failing.

## 1.0.6 (2026-10-22)

- New "Decided" section: `journal_decision_add(name, decision, why, aliases, see, date)` records what the owner decided as one line, with every word someone might use for it.
- `journal_search`: each result carries `current_state` and `already_decided`; a search with few matches returns a hint to try other words.
- `journal_before_build`, the before-build hook and the start brief show the decisions too.
- Better before-build matching; new synonym groups; docs fixes.

## 1.0.5 (2026-10-22)

- Built-in manual for any AI, "Already exists" registry, `journal_before_build` and an optional before-build hook.
- Search with synonyms in two languages; start brief with pending work first; "database is locked" fix.

## 1.0.4 (2026-10-20)

- Search never answers from an old copy: changed journals are re-read before each search.

## 1.0.3 (2026-10-06)

- Purchased journals and drafts are readable again after the 1.0.2 hardening.

## 1.0.2 (2026-10-06)

- Security: read/append/update accept only journal files; `journal_create` rejects `../`; the connect token travels in a header.
