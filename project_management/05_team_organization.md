# Team Organization

| Member | Responsibilities |
| --- | --- |
| Youssef (ytaoussi) | Engine, scene manager, menu, high score and instructions scenes |
| Hisham (hel-hamo) | Configuration parser, game scene logic, ghost movement |

Some parts, such as the maze and collisions, were worked on together.

**Approach:** engine first, to make the rest of the project easier to manage. Once an unpolished version was ready, Hisham built on it and reported bugs.

**Communication:** in real time.

**Version control:** separate branches (including `engine`, `maze`, `config-parser`, `parser`, `container`, `game_scene` and `instructions_scene`), merged between each other and into `master`.

**Decisions and issues:** discussed in real time. Hisham reported engine bugs as he used it.
