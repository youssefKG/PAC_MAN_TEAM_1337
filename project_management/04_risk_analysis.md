# Risk Analysis

| Problem | Impact | Response |
| --- | --- | --- |
| Maze and cell sizes are not fixed | Collisions were hard to get right | Collision logic adapted to the variable sizes |
| Movement based on elapsed time | Game loop bug | Changed the game loop approach |
| Race-like bug between input events and the game loop | Unreliable state updates | Identified and fixed |
| Slow path search | Ghosts froze | Reworked path finding |
| High memory use | Heavy program | Reduced in steps (one change: 400 MB to 247 MB) |

## Open risks

| Risk | Mitigation |
| --- | --- |
| The maze package is reinstalled at review | Test with a clean install |
| The configuration is changed at the defense | Test missing and invalid values |
| The packaged build fails on another machine | Test the package on a second machine |
