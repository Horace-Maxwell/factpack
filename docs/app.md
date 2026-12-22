# The app

```bash
factpack open
```

It opens in your browser and shows every edition this machine has written (`data/out/`). `factpack init` sets up your own and opens the first one. To look around first, without a
key, `factpack demo --open` fills it with invented news.

It is a small web server on your own machine, at `http://localhost:8017`. There is no account, nothing is uploaded, and
the page loads nothing from other sites. What you save, follow or read stays with you.

## Reading

- **Three lengths.** *Brief* is the one-minute version, *Main* has the 20 or so most important stories, with at least the
  top two of every section, *All* is the whole edition. Each says how many minutes it takes. Short editions have no *Main*.
- **The tick after a sentence** means FactPack matched it to a line in a source. Click the sentence to see that line and
  open its page. A sentence without a tick is one it could not match to a single line: a judgment, or a fact put
  together from several places.
- **One outlet** beside a story's source means only one outlet reported it.
- **Cut sentences.** At the end of a story, *Show what* lists the sentences the guards took out and the reason.
- **The story so far.** When a story goes on, its page lists the other days it was told on. Each day looks two weeks back.
  FactPack finds them by comparing texts, so now and then one is missing or belongs to a sister story.
- **Listen** reads the edition or one story aloud with your device's own voice.
- **Search** covers every edition you have. The calendar opens any day.

| Key | |
|---|---|
| `j` `k` | next, previous story |
| `e` | the source line of the next sentence |
| `s` | save the story |
| `1` `2` `3` | the three lengths |
| `[` `]` | earlier, later edition |
| `l` | listen, or stop |
| `/` | search |
| `Esc` | close, or go back |

## Following and hiding

On the *Following* page, add a name or a topic:

- **Follow** marks stories about it, lists all of them, and moves it up when FactPack chooses the next edition. It still has
  to be news: following is a preference, not a guarantee.
- **Hide** leaves those stories out of the next edition, and folds them away in the ones you have. The page says how many
  were hidden, and one click shows them.

A name FactPack knows (`Google`, `谷歌`) covers its products and its names in other languages. Any other word is matched as
written, in headlines. The same can be set in your [settings](configuration.md#about-you), together with a line about who
you are. What you choose in the app is kept in `data/interests.json` and wins over the settings.

## On your phone

```bash
factpack open --lan
```

This prints a second address, with a key in it, for other devices on the same network. Open it once and the phone
remembers the key. Whoever has the address can read your editions while you are on that network, so keep it to yourself.
The connection is plain HTTP: use it at home, not in a café.

To put the app on the home screen and read without a connection, the phone needs an HTTPS address. A private network such
as [Tailscale](https://tailscale.com/kb/1312/serve) can give this machine one:

```bash
tailscale serve --bg 8017
factpack open --no-browser --host my-mac.example-tailnet.ts.net
```

`--host` is the name you open it by. FactPack answers only to the names it knows, so another website can't reach your
editions through your browser. Everyone on that private network can read them.

## Other editions, other places

| Command | |
|---|---|
| `factpack open --from FOLDER` | editions from another folder: `DAY/digest.json` as in `data/out/`, or `DAY.json` as in an archive repo |
| `factpack open --port 9000` | another port |
| `factpack open --out FOLDER` | the app and the editions as plain files, for a static host |

> [!WARNING]
> Files on a public host can be read by everyone. An edition quotes lines from the articles it is based on, and those
> belong to their publishers. Put them behind a login, or keep them on your own machine.
