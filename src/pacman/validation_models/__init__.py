from pydantic import BaseModel, RootModel


class PlayerScoreModel(BaseModel):
    name: str
    points: int


class PlayerScoreRootModel(RootModel[list[PlayerScoreModel]]):
    ...
