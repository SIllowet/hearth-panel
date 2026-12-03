# Changelog

## 1.8.0

Hearth now sets itself up. Double-click `start-panel.bat` on a bare PC and you
end up with a running panel and a world that starts, without visiting a single
download page.

- **Python is installed for you** if the launcher cannot find one anywhere:
  winget first, the official python.org installer otherwise. Per-user, so no
  admin prompt, with "Add to PATH" ticked. The Microsoft Store's fake `python`
  is no longer mistaken for the real thing.
- **Java is fetched for you.** On start Hearth downloads the Java your worlds
  need (Temurin, from Adoptium) into its own `runtime/` folder, checked against
  the checksum Adoptium publishes. Starting a world whose Java is missing
  downloads it first and then starts the world by itself; making a new world
  gets its Java ready in the background.
- **Pillow** (for world icons) is pip-installed for your user on start.
- **A desktop shortcut** is added on the first start - once. Delete it and it
  stays deleted.
- **Setup shows the progress**, and the Java problem now has a *Set it up for
  me* button instead of a link.
- **Off switch:** `"autoSetup": false` in `config.json`, or
  `HEARTH_NO_AUTOSETUP=1`. Updates never touch `runtime/`.

## 1.7.0

The AI got more to work with, and gets answers right more often. None of it
could be tried against a live model while writing it - the new behaviour is
covered by tests that script the model's replies - so treat this as a release
to watch on your own server.

- **It can look things up before it answers.** New tools: who's online, the
  world's public settings, exact arithmetic (stacks, distances), saved places,
  the server log, read-only questions to the server itself (`data get`,
  `time query`, `gamerule`, `worldborder get`...), and the backup list. Ask
  "what went wrong at 10pm?" and it reads the log instead of guessing.
- **And do a few things in the panel.** Remind someone in N minutes, save or
  forget a named place, remember a fact about the server, take a backup.
  Places and facts show on the AI tab, each with a forget button.
- **Tools are gated by you, not by the model.** Each is "anyone" or "trusted
  only", enforced against the real trusted list; log lines are scrubbed of IP
  addresses; the server query only passes a short list of read-only commands
  and refuses anything that changes the world. Every tool has a switch.
- **Chat commands that don't need the model.** `ember help`, `tools`, `status`,
  `whoami`, `notes`, `forget me`, `places`, `bye`. Answered by the panel
  instantly, so they cost nothing and still work when the brain is down. Inside
  an open conversation they need a `!` (`!help`) so ordinary talk like "help me
  find diamonds" is never mistaken for one.
- **It gets one go at fixing a bad command.** An invented command, a missing
  argument, or `@s` / `~ ~ ~` (the console has no body to be relative to) is
  handed back with the reason before anything reaches the console or the chat.
  Refusals about trust or the blocked list are never retried.
- **Fewer silent failures.** A busy provider (429/5xx) or a dropped connection
  gets one more try. If the brain still doesn't answer, it says so in chat once
  every two minutes instead of ignoring people. Replies wrapped in `<think>`
  blocks, code fences, or chatty prose around the JSON are understood, and a
  reply cut off mid-way still delivers its line.
- **Paper and Spigot commands** `tps`, `mspt`, `version` and `plugins` join the
  toolbelt - so "is it lagging?" has an answer.
- The updater now ships `ai_tools.py`.

## 1.6.0

- **Setting up playit is one button.** It used to be seven steps on two
  websites: make an account, add an agent, copy its secret, paste it in, add a
  tunnel, copy its address, paste that into the world. Now **Set up playit**
  downloads the agent, opens playit.gg, and once you press Approve there the
  key arrives by itself - the same way playit's own program links an account.
- **Hearth finds each world's address.** It asks playit which tunnels it
  serves and gives every world the one pointed at its port. If a world has
  none yet, Setup says exactly what to add on playit.gg and picks it up the
  moment you do. An address you typed in yourself is never overwritten.
- **The public door opens with the world.** The README always said the tunnel
  starts with your world; it didn't - it needed its own click on Home, easy to
  miss while friends were waiting. Now lighting a world opens it too.
- **Home shows every way in.** "Connect with localhost" only ever worked on
  your own PC. Home now lists the address for friends anywhere, on your
  Tailscale network and on your wifi, each one tap to copy - with the port
  added when it isn't the usual one.
- **Setup recommends straight away.** Who is joining decides the answer far
  more often than your connection does, so the recommendation appears as soon
  as you pick, and the connection check is there for when you want to forward
  a port. "Letting people in" now sits right under the checks instead of at
  the bottom, and Home's button takes you straight to it.
- playit can be linked before you have made a world.

## 1.5.0

- **Hearth notices when a world crashes.** A world that fell over used to
  just look asleep. Now Home says it crashed, why - out of memory, the wrong
  Java, a mod built for another version, a port someone else holds - what to
  do about it, and shows the last lines before it stopped.
- **And brings it back.** If people were playing, it starts the world again
  after ten seconds - up to three times in ten minutes, then it leaves it off
  rather than loop on something broken. A world that never finished starting
  is never restarted, and `/stop` is never mistaken for a crash. Switch it off
  per world in Settings.
- **Stopping a world left running from before no longer kills it.** If the
  panel was closed and reopened while a world ran, Stop used to end it with
  `taskkill /F`, losing everything since its last autosave - up to five
  minutes of building. Worlds now have RCON switched on, with a long random
  password, so Hearth can still ask them to save and stop. Console commands
  reach those worlds too, and their 2-hourly backups save the world first.
- **The right Java for each world.** Hearth only looked for Microsoft's Java,
  and took the newest it found whatever the world needed. It now finds Java
  from Adoptium, Oracle, Zulu, Corretto and Liberica, `JAVA_HOME`, and the
  one the Minecraft launcher installs, and starts each world on the Java its
  version asks for. A world that needs a newer Java than the PC has is
  stopped before launch with what to install, instead of crashing.
- Java 8 is no longer read as "Java 1".

## 1.4.0

- **Other web pages can no longer drive the panel.** Listening on `127.0.0.1`
  keeps other computers out, but any page open in your browser could still
  send it commands, and a plain form was enough to do it — no warning, nothing
  in the console. Hearth now checks that a request came from its own page and
  turns away everything else, including a hostile domain name pointed at
  `127.0.0.1`.
- **Backups no longer lose the Nether and the End.** Paper and Spigot keep
  those in folders beside the world rather than inside it, so a backup of
  "the world" was quietly saving the overworld and nothing else. Every
  dimension now goes in together, along with `server.properties`, the ops
  list and the whitelist — so if you ever lose the whole folder, the zip has
  what you need. A restore puts every dimension back together; it leaves your
  current settings alone rather than quietly reverting them.
- **Back up now saves the world first.** It used to copy whatever happened to
  already be on disk, which on a busy server is not what you just did.
- **Players stop disappearing from the panel.** Who is online was worked out
  by re-reading the console, so on a chatty server the "joined the game" line
  scrolled off the end and the player vanished from the panel while still
  standing in the world.
- **Downloads are checked before they are installed.** Mods are verified
  against the checksum the catalogue published for that exact build, Fabric
  jars are checked for being jars at all, and nothing is written into place
  until it has passed. Hearth's own updates are now verified against a
  checksum file fetched separately from the code — if they do not match, the
  update is thrown away rather than installed.
- **Your playit secret is off the command line**, where every other program on
  the PC could read it.
- **See the whole log.** The Console tab only ever held output from this run of
  the panel. "Open the full log file" reads the world's own `logs/latest.log`,
  for when you want to know why it stopped last night.
- The console now keeps 2000 lines instead of 500, and the panel fetches only
  what is new instead of the whole console every second and a half.
- Backups can live outside the world folder — set `backupsRoot` in
  `config.json`.
- Two backups taken in the same second no longer overwrite each other, and two
  restores in the same second no longer collide.
- A restore that fails partway now leaves your world back under its own name
  rather than a half-written one beside it.
- `config.json` is written whole or not at all, so a crash partway through
  can't leave it unreadable.
- Hearth now has a test suite: `python -m pytest tests -q`.

## 1.3.0

- **Hearth fetches playit for you.** One button. It comes from playit's own
  signed release, and Hearth checks the signature before keeping it — if it is
  not signed by playit, it is thrown away.
- **No more editing config.json by hand.** Paste your playit secret into the
  box in Setup and Hearth saves it for you. That was the fiddliest step in the
  whole setup and it is gone.
- Setting up playit is now three plain steps that tick themselves off as you
  go, instead of a wall of instructions.

## 1.2.0

- **Hearth now helps you pick how people join.** Tell it who is coming — your
  house, a few friends, or anyone you send the address to — and it looks at
  your connection and says which option will actually work, and why.
- It can tell when your provider gives you a shared address, in which case
  forwarding a port cannot work at all, and when you have two routers stacked,
  which makes it a chore. Better to know before you spend an evening on it.
- playit, Tailscale and forwarding a port are now three equal choices rather
  than one assumed default. Anything you already have installed is marked.
- playit is no longer listed as something Hearth is missing. It never was.

## 1.1.0

- **Hearth opens in its own window.** No address bar, no browser tab. It gets
  its own button on the taskbar, so it minimises, alt-tabs and closes like any
  other program. Closing your browser no longer closes Hearth.
- **Desktop shortcut.** Setup can put Hearth on your desktop for you, with its
  own icon. One double-click to open it.
- Hearth now has an icon.

## 1.0.0

First tracked version.

- **Setup checks.** Hearth now looks at what it needs when it starts and, if
  something is missing, says so in plain words with a link that fixes it. It
  never installs anything for you.
- **Updates.** Hearth checks for a newer version and can fetch it for you. The
  new copy is swapped in the next time you start it. Your worlds, backups,
  settings and API keys are never touched.
- **Sharing.** Notes on the ways to let friends in: the playit tunnel,
  Tailscale, or forwarding a port on your own router.
