# Deployment

## How the daily run keeps going

A scheduler calls `factpack run` every 5 minutes. Each call asks one question, "is today's brief delivered?", and if
not, takes the next step:

| Before `schedule.prepare_at` | wait |
|---|---|
| no edition yet | build it (then hold it until `delivery.send_at`) |
| edition built, time to send | send it to every target that hasn't had it |
| delivered | nothing (and the after-delivery tasks, once) |
| after `schedule.give_up_at` | stop for the day, say so once; tomorrow starts fresh |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/arch-daily-run-dark.png">
  <img alt="Lifecycle of factpack run: Wait → Build → Hold → Send → Delivered; a failed build or send backs off by cause and retries the same step; past give_up_at the day ends as Gave up, with an alert." src="assets/arch-daily-run-light.png" width="100%">
</picture>

A call with nothing to do returns in about a second. So nothing special happens after a reboot, a long sleep or a
network outage: the first call once the machine and the network are back finishes the day. A brief that goes out more
than 30 minutes after `send_at` says so at the top, with the reason ("⏰ 2h 15m late today (network outage)").

What makes it safe to call that often:

- **One run at a time.** A lock per data dir; a run holding it longer than `schedule.max_run_min` (180) is treated as
  stuck and stopped by the next call.
- **Never twice.** An edition, once built, is reused; each target receives it at most once (a per-message ledger,
  so a send that breaks half-way resumes where it stopped).
- **Backoff by kind of failure.** No network: try again on the next call (checking is cheap). Most sources failing:
  10, 20, 40, 60 minutes. A problem with the model account or the configuration: every 30 minutes. A channel failing:
  2 to 30 minutes.
- **Alerts once.** If the brief is still not out `schedule.alert_after_min` (20) minutes after `send_at`, the chat is
  told once. An alert raised during a build (low balance, account problem) goes out once per day, not per retry.

`factpack status` shows the day's state as JSON, including `next_action` and when. `factpack doctor` checks the
machine and the configuration and prints fixes. See [configuration](configuration.md#schedule-and-monitoring) for the
settings.

## On your own machine: `factpack schedule install`

```bash
uv tool install factpack                 # a stable path for the scheduler (uvx runs from a temporary copy)
factpack schedule install                # macOS: a launchd agent; Linux: a systemd user timer
factpack doctor                          # what would still stop the daily run on this machine
```

- **macOS:** `~/Library/LaunchAgents/dev.factpack.run.plist`, every 5 minutes (`StartInterval`), at login
  (`RunAtLoad`) and at the prepare and send times (`StartCalendarInterval`, which launchd also fires on wake if the
  Mac slept through it). Log: `~/Library/Logs/factpack/run.log`.
- **Linux:** `~/.config/systemd/user/factpack.{service,timer}`: every 5 minutes, 2 minutes after boot, and at the
  prepare and send times in your timezone with `Persistent=true`, so a time missed while the machine was off runs at
  the next boot. Run `sudo loginctl enable-linger $USER` so it runs without a login session.

`factpack schedule show` prints the files without installing them; `factpack schedule uninstall` removes them.
Keys go in `<instance>/.env` (or `$FACTPACK_HOME/.env`), `chmod 600`; FactPack reads that file itself, so the job
definition holds no secrets.

## An always-on Mac (Mac mini) checklist

`factpack doctor` checks each of these and prints the command to fix it:

- **Sleep.** `sudo pmset -a sleep 0`, or a scheduled wake before the prepare time
  (`sudo pmset repeat wakeorpoweron MTWRFSU 08:20:00`). launchd does not wake the Mac by itself.
- **Power cuts.** `sudo pmset -a autorestart 1` so it starts again when power returns.
- **Restarts without anyone there.** A LaunchAgent runs only in a logged-in session. With FileVault on, a Mac that
  restarts (power cut, crash) waits at the login window and nothing runs until someone logs in. For a dedicated
  server, turn FileVault off and set automatic login for the account that runs FactPack (System Settings → Users &
  Groups). If FileVault must stay on, use `sudo fdesetup authrestart` for planned restarts and rely on the heartbeat
  below to hear about unplanned ones.
- **An outside check.** A machine that is off can't report itself. Set `monitoring.heartbeat_url` (or
  `FACTPACK_HEARTBEAT_URL`) to a [Healthchecks.io](https://healthchecks.io) check, or a self-hosted Healthchecks or
  Uptime Kuma push monitor. FactPack pings `<url>/start` when it starts real work, `<url>` when the brief is
  delivered, and `<url>/fail` when it gives up for the day. Give the check a period of 1 day and a grace time that
  ends when you would want to know (for example 2 hours after `send_at`); the service then emails or messages you if
  no brief went out, whatever the reason.

## Docker Compose (FactPack + RSSHub)

```bash
cp .env.example .env               # API key, delivery credentials
cp -r instance.example instance    # set rsshub.base_url: http://rsshub:1200 and paths.data_dir: /data
docker compose run --rm factpack daily            # build once, to try it
```

Then let the host's cron call `factpack run` every 5 minutes:

```
*/5 * * * *  cd /path/to/factpack && docker compose run --rm factpack run >> data/cron.log 2>&1
```

## Reference: macOS + launchd with OpenClaw

What the production instance runs, in `deploy/macos/`. One LaunchAgent calls `run_daily.sh` every 5 minutes, at
login and at the prepare and send times. Around `factpack run` it adds:

- self-healing for a local RSSHub and the OpenClaw gateway (Discord and WhatsApp), only right before real work;
- shadow mode (`FACTPACK_SEND=0`): build the edition, never send;
- after delivery, once a day: `evolve`, a commit of evolve's state in the repo that holds your instance, `archive` and
  `reports`; a step that fails is retried on the next two calls, without repeating the steps that worked;
- optional updates (`FACTPACK_UPDATE=release`): after the day's work, move the checkout to the newest release tag
  (never backwards, never over local changes), run `uv sync`, and go back if `factpack status` then fails. The next
  day runs the new version.

```bash
cp deploy/macos/env.example deploy/macos/env   # FACTPACK_INSTANCE, FACTPACK_SEND, service labels
uv run python deploy/macos/install_launchd.py  # installs the job (and removes the old separate watchdog)
uv run factpack doctor
```

The prepare and send times come from the engine (`settings.timezone`), so the script hard-codes no time zone. Re-run
the installer after changing those times or the Mac's time zone.

## GitHub Actions

`.github/workflows/daily-brief.yml` runs `factpack run --now` on a schedule, with three later catch-up runs that do
nothing once the day is delivered. Setup: [docs/github-actions.md](github-actions.md).
