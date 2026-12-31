# Project Analysis and Choices

| Need | Choice | Reason or effect |
| --- | --- | --- |
| Manage a growing game | Build our own engine first | Makes the rest of the project easier to manage |
| Graphics | MLX42 with Python bindings | The subject requires MLX or a similar library |
| Separate screens | Scene manager and state machines | Each scene's logic can be developed separately |
| Reuse | Maze and entities in a common folder | Shared by the instructions and game scenes |
| Game loop | Changed from elapsed-time movement | The first approach caused a bug |
