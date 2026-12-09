from pydantic import BaseModel, ConfigDict, Field


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)
    deskripsi: str | None = None


class MatkulOut(MatkulIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
