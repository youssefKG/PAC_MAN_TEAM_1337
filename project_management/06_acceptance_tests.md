# Acceptance Test Plan

| Feature | Test | Result |
| --- | --- | --- |
| Configuration | Missing file, bad JSON, bad values, comments: no traceback | Not recorded |
| Movement | Pac-Man cannot cross walls, on several maze sizes | Not recorded |
| Ghosts | Chase, flee when edible, respawn in corner | Not recorded |
| Scoring and lives | Points add up, game ends at zero lives | Not recorded |
| Levels | Timer, level change, at least 10 levels | Not recorded |
| Highscores | Top 10, name rules, missing or corrupt file | Not recorded |
| Menus | Pause, resume, return to menu, victory, game over | Not recorded |
| Package | Install and launch from the platform | Not recorded |

## Bugs found and fixed (from commit history)

| Date | Bug |
| --- | --- |
| 2 December | Pac-Man animation lag when changing direction |
| 6 December | Data race between events and game loop |
| 21 December | Pac-Man eaten between two cells |
| 24 December | Ghost respawn and frightened movement |
| 27 December | Result component mounting |
