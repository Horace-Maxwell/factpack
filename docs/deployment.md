# Deployment

Every option runs the same command: `factpack daily --send`.

It is idempotent:
- it takes a lock, so two runs can't race;
- it reuses the day's edition once it exists (`--rebuild` forces a new one, and needs `--force` once the day was delivered);
- each target receives the edition at most once.

`factpack status` prints the day, data dir and delivery state as JSON for scripts.

FactPack runs on macOS and Linux (it uses POSIX file locks). On Windows, use Docker or WSL.

## Docker Compose (FactPack + RSSHub)

```bash
cp .env.example .env               # API key, delivery credentials
cp -r instance.example instance    # set rsshub.base_url: http://rsshub:1200 and paths.data_dir: /data
docker compose run --rm factpack daily            # build only
docker compose run --rm factpack daily --send     # build + deliver
```

Schedule the last line with cron or a systemd timer.

## Reference: macOS + launchd

This is what the production instance runs, in `deploy/macos/`.

**Schedule.** Slots run at 08:30, 10:00 and 11:30 ET. The 08:30 run builds, then holds until `delivery.send_at`. Later slots are catch-ups.

**Safeguards:**
- every step has a timeout, and the whole run has a 3-hour ceiling;
- a local RSSHub and the OpenClaw gateway are restarted if they stop responding;
- a final failure posts an alert;
- a separate watchdog re-runs a missed day.

**After delivery** it runs `evolve`, commits evolve's state in your instance repo, then runs `archive` and `reports`.

```bash
cp deploy/macos/env.example deploy/macos/env   # FACTPACK_INSTANCE, FACTPACK_SEND, keys, service labels
uv run python deploy/macos/install_launchd.py  # installs the daily job and the watchdog (LaunchAgents)
```

The day and the data directory always come from `factpack status`, so the scripts follow `settings.timezone`. The launchd slot times themselves are defined in ET in `install_launchd.py`.

## Planned: GitHub Actions

A scheduled workflow with a timezone-aware cron, RSSHub as a service container and webhook or Telegram delivery, so no laptop has to be awake.
