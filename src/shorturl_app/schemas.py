from pydantic import BaseModel

class ShortenRequest(BaseModel):
    url: str


class ShortenResponse(BaseModel):
    short_id: str
    full_url: str

    class Config:
        from_attributes = True
