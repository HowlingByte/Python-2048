---
icon: lucide/database
description: Where Python-2048 stores the high score and player settings.
---

# Saved data

Python-2048 keeps player data outside the project and executable folders.

| Data | File |
| --- | --- |
| High score | `high_score.json` |
| Game in progress | `game.json` |
| Statistics | `stats.json` |
| Sound setting | `settings.json` |

## Locations

| System | Folder |
| --- | --- |
| Windows | `%LOCALAPPDATA%\Python-2048` |
| Linux | `~/.local/share/Python-2048` |
| macOS | `~/Library/Application Support/Python-2048` |

The game saves after each move, so closing the window and starting it again continues the current game.

## Discord

Open the Discord desktop application before starting Python-2048 to show the current score on your profile.

Python-2048 also starts normally without Discord. Closing Discord or missing Discord permissions does not stop the game.
