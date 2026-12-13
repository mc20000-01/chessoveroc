# Chessoveroc

A single-page chess client with in-game chat, overlays and a lobby. It is a
static front end: the UI, board rendering and socket handling all live in
`main.py`, which is an HTML document despite the extension. It connects over a
websocket to `/web` on whatever host serves the page, and speaks a small JSON
`message_new` protocol for lobby/game channels.

## Run it

```sh
python3 -m http.server 8080
# open http://localhost:8080/main.py
```

`watch.py` is a reload helper that restarts `main.py` when it changes:

```sh
python3 watch.py
```

It launches `main.py` with the Python interpreter, so with the current file
layout it exits immediately with a syntax error (the file is HTML). Serve the
folder with any static web server and open `main.py` in a browser instead; the
page then connects back to `/web` on that same host.
Renaming `main.py` to `index.html` is enough to make the reload loop work with
a static server, but the front end does not depend on the name.

## Features

- board with drag/click moves, legal-move checks and promotion
- per-game chat plus lobby chat, driven by `message_new` socket messages
- player list, invites and spectating channels
- piece sets and board tiles under `tiles/` (`staunty` set, SVG pieces)
- dark Discord-like theme, responsive layout

## Files

```
main.py        the whole front end (HTML + CSS + JS)
watch.py       file-watch reload helper
tiles/         board tiles, piece SVGs, promotion/capture variants
```

## License

MIT — see [LICENSE](LICENSE).
