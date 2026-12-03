from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator

app = FastAPI()

movies = [
    {"id": 1, "title": "Inception", "year": 2010, "genre": "Sci-Fi"},
    {"id": 2, "title": "The Matrix", "year": 1999, "genre": "Sci-Fi"},
    {"id": 3, "title": "Parasite", "year": 2019, "genre": "Thriller"},
]

MAXIMUM_YEAR = 2026 + 5  # current year + 5, same rule as the Express version


def check_text(v: str | None) -> str | None:
    if v is not None and not v.strip():
        raise ValueError("must be a non-empty string")
    return v


def check_year(v: int | None) -> int | None:
    if v is not None and (v < 1888 or v > MAXIMUM_YEAR):
        raise ValueError("must be a valid integer")
    return v


class MovieCreate(BaseModel):
    title: str
    year: int
    genre: str

    _title_ok = field_validator("title")(check_text)
    _genre_ok = field_validator("genre")(check_text)
    _year_ok = field_validator("year")(check_year)


class MovieUpdate(BaseModel):
    title: str | None = None
    year: int | None = None
    genre: str | None = None

    _title_ok = field_validator("title")(check_text)
    _genre_ok = field_validator("genre")(check_text)
    _year_ok = field_validator("year")(check_year)


def find_index(movie_id: int) -> int:
    for i, m in enumerate(movies):
        if m["id"] == movie_id:
            return i
    raise HTTPException(status_code=404, detail={"code": "MOVIE_NOT_FOUND", "message": "Movie not found"})


@app.get("/")
def root():
    return {"message": "Hello from FastAPI"}


@app.get("/movies")
def get_movies(
    genre: str | None = None,
    min_year: int | None = None,
    sort: str | None = None,
):
    result = list(movies)  # copy, like [...movies] in Express

    if genre is not None:
        result = [m for m in result if m["genre"].lower() == genre.lower()]

    if min_year is not None:
        result = [m for m in result if m["year"] >= min_year]

    if sort is not None:
        if sort == "year":
            result.sort(key=lambda m: m["year"])
        elif sort == "title":
            result.sort(key=lambda m: m["title"].lower())
        else:
            raise HTTPException(status_code=400, detail={"code": "INVALID_QUERY", "message": "sort must be 'year' or 'title'"})

    return result


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    return movies[find_index(movie_id)]


@app.post("/movies", status_code=201)
def create_movie(body: MovieCreate):
    new_id = max(m["id"] for m in movies) + 1
    movie = {"id": new_id, **body.model_dump()}
    movies.append(movie)
    return movie


@app.put("/movies/{movie_id}")
def replace_movie(movie_id: int, body: MovieCreate):
    index = find_index(movie_id)
    movies[index] = {"id": movie_id, **body.model_dump()}
    return movies[index]


@app.patch("/movies/{movie_id}")
def update_movie(movie_id: int, body: MovieUpdate):
    index = find_index(movie_id)
    for field, value in body.model_dump(exclude_unset=True).items():
        movies[index][field] = value
    return movies[index]


@app.delete("/movies/{movie_id}", status_code=204)
def delete_movie(movie_id: int):
    movies.pop(find_index(movie_id))
