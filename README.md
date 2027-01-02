# Hindsight

A free chess game reviewer that runs entirely in your browser. It grades every move with Stockfish, explains mistakes, and turns them into practice. Link a Chess.com username to load that player's public rapid games, or paste a PGN.

Nothing is sent to a server of ours: there isn't one. Games come straight from Chess.com's public API, the analysis runs on your device, and everything it saves stays in your browser unless you turn on syncing.

Not affiliated with Chess.com, Lichess or Stockfish.

## Install on a phone

Open the site in Safari or Chrome, open the Share menu (or the browser menu), and choose **Add to Home Screen**. After the first load it works offline, except for fetching new games. Maia (about 23 MB) downloads once, the first time you practice an opening.

## Keep devices in step

Settings has **Sync my devices**. It stores your data on a `postmortem-sync` branch of a private repository in your own GitHub account, using a key (a fine-grained token) that you make and that only opens that repository. Changes from each device are merged. The key stays in your browser and is never put in backups or in the repository; public repositories are refused.

## Build

`python3 build.py` packs `src.html`, the engine and the data into `index.html` (one file that works from disk) and `docs/` (the website).

## What's inside

| Part | Source | License |
|---|---|---|
| Stockfish 19 lite (WebAssembly) | [nmrugg/stockfish.js](https://github.com/nmrugg/stockfish.js), from [Stockfish](https://github.com/official-stockfish/Stockfish) | GPL-3.0 |
| Opening names | [lichess-org/chess-openings](https://github.com/lichess-org/chess-openings) | CC0 |
| Puzzles and what players play | [database.lichess.org](https://database.lichess.org/) | CC0 |
| Maia-3 5M, which estimates what people play where there are too few Lichess games, and plays the opponent in Finish the win | [CSSLab/maia3](https://github.com/CSSLab/maia3), converted by [maia3-js](https://www.npmjs.com/package/maia3-js) | AGPL-3.0, [copy](web/maia/LICENSE.txt) |
| ONNX Runtime Web, which runs Maia | [microsoft/onnxruntime](https://github.com/microsoft/onnxruntime) | MIT |
| Schibsted Grotesk font | [Google Fonts](https://fonts.google.com/specimen/Schibsted+Grotesk) | OFL 1.1 |

Because it includes Stockfish, Hindsight as a whole is released under the [GPL-3.0](LICENSE).
