from pydantic import BaseModel


class PredictRequest(BaseModel):
    percentile: float

    category: str = "OPEN"

    gender: str = "Male"

    branch: str | None = None

    college_name: str | None = None

    home_university: str | None = None

    chance: str = "Any"

    limit: int = 100