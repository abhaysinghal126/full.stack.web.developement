# Week 2 Study Diary

**Student:** Abhay Singhal
**Course:** Backend Development
**Project:** `movie-api` (Node.js + Express, in-memory array)
**Git repo:** [PLACEHOLDER: add my GitHub link — local repo initialized and committed, needs to be pushed as public]

---

## Implementation

### Endpoints implemented

All six endpoints plus query params on `GET /movies`:

- `GET /movies` — 200 with array; optional `genre` (case-insensitive), `minYear` (integer), `sort=year|title`
- `GET /movies/:id` — 200 with movie, 404 `MOVIE_NOT_FOUND`
- `POST /movies` — 201 with created movie, server assigns `max(id)+1`; 400 on invalid data
- `PUT /movies/:id` — full replacement, keeps `id`; 200 / 400 / 404
- `PATCH /movies/:id` — partial update (`partial=true`); 200 / 400 / 404
- `DELETE /movies/:id` — 204 with no body; 404 if missing

Movie shape this week: `{ id, title, year, genre }` — `director` was replaced by `genre`.

Starting data:

```javascript
let movies = [
  { id: 1, title: "Inception", year: 2010, genre: "Sci-Fi" },
  { id: 2, title: "The Matrix", year: 1999, genre: "Sci-Fi" },
  { id: 3, title: "Parasite", year: 2019, genre: "Thriller" }
];
```

### Relevant code extracts

`validateMovie` (exact function from the assignment):

```javascript
function validateMovie(body, partial = false) {
  const errors = [];
  const maximumYear = new Date().getFullYear() + 5;

  if (!partial && body.title === undefined) errors.push("title is required");
  if (body.title !== undefined && (typeof body.title !== "string" || body.title.trim().length === 0)) {
    errors.push("title must be a non-empty string");
  }

  if (!partial && body.year === undefined) errors.push("year is required");
  if (body.year !== undefined && (!Number.isInteger(body.year) || body.year < 1888 || body.year > maximumYear)) {
    errors.push("year must be a valid integer");
  }

  if (!partial && body.genre === undefined) errors.push("genre is required");
  if (body.genre !== undefined && (typeof body.genre !== "string" || body.genre.trim().length === 0)) {
    errors.push("genre must be a non-empty string");
  }

  return errors;
}
```

Query filtering/sorting — always works on a copy `[...movies]`, never mutates the original:

```javascript
app.get("/movies", (req, res) => {
  const { genre, minYear, sort } = req.query;
  let result = [...movies];

  if (genre !== undefined) {
    result = result.filter((m) => m.genre.toLowerCase() === genre.toLowerCase());
  }

  if (minYear !== undefined) {
    if (minYear.trim() === "") {
      return res.status(400).json({
        error: { code: "INVALID_QUERY", message: "minYear must be a valid integer" }
      });
    }
    const year = Number(minYear);
    if (!Number.isInteger(year)) {
      return res.status(400).json({
        error: { code: "INVALID_QUERY", message: "minYear must be a valid integer" }
      });
    }
    result = result.filter((m) => m.year >= year);
  }

  if (sort !== undefined) {
    if (sort === "year") {
      result.sort((a, b) => a.year - b.year);
    } else if (sort === "title") {
      result.sort((a, b) => a.title.localeCompare(b.title));
    } else {
      return res.status(400).json({
        error: { code: "INVALID_QUERY", message: "sort must be 'year' or 'title'" }
      });
    }
  }

  res.status(200).json(result);
});
```

PUT vs PATCH routes:

```javascript
// PUT: full replacement — validateMovie(body, false), then replace whole object
movies[index] = { id, title: body.title, year: body.year, genre: body.genre };

// PATCH: partial update — validateMovie(body, true), update only provided fields
if (body.title !== undefined) movies[index].title = body.title;
if (body.year !== undefined) movies[index].year = body.year;
if (body.genre !== undefined) movies[index].genre = body.genre;
```

Middleware order in `app.js`:

```javascript
app.use(express.json());
// app.use(morgan("dev"));          // simple logger was demonstrated, then disabled
app.use(morgan("dev"));
// ... routes ...
app.use((req, res) => { /* 404 ROUTE_NOT_FOUND */ });   // unknown route, after routes
app.use((err, req, res, next) => { /* error handler, last */ });
```

### How PUT and PATCH differ in my implementation

PUT calls `validateMovie(body, false)` (all fields required) and then replaces the whole object at `movies[index]`, keeping the `id`. PATCH calls `validateMovie(body, true)` (fields optional) and only assigns properties where `body.x !== undefined`. So PUT is a complete overwrite; PATCH is a partial merge.

### Validation rules

| Field | Rule (from `validateMovie`) |
|-------|------------------------------|
| `title` | required (POST/PUT); if present must be a non-empty string |
| `year` | required (POST/PUT); if present must be an integer, 1888 ≤ year ≤ currentYear + 5 |
| `genre` | required (POST/PUT); if present must be a non-empty string |

`partial=true` (PATCH) skips the "required" checks but still validates any field that is present.

### Query parameters supported

| Param | Example | Effect |
|-------|---------|--------|
| `genre` | `?genre=thriller` | case-insensitive filter on `genre` |
| `minYear` | `?minYear=2010` | keeps movies with `year >= 2010`; non-integer → 400 `INVALID_QUERY` |
| `sort` | `?sort=year` or `?sort=title` | sorts the copied result; any other value → 400 `INVALID_QUERY` |

They combine: `?genre=Sci-Fi&minYear=2000&sort=year` returned Inception (2000) and Arrival (2016).

### PUT and PATCH questions

**Replace vs partial update:** PUT replaces the entire movie object — every field must be sent and the old object is discarded. PATCH merges — only the fields sent are changed, everything else stays.

**Why PUT requires all properties:** because it is a full replacement. If a field were missing, the replaced movie would lose that data (e.g. no `genre`), so requiring all fields keeps the movie shape consistent.

**Why PATCH is convenient:** clients often only want to change one field (e.g. fix a year) without resending the whole movie, and missing fields are simply left unchanged.

**What happens if `genre` is missing in PUT vs PATCH** (real responses):

PUT `/movies/1` with `{"title":"X","year":2000}`:

```json
{"error":{"code":"VALIDATION_ERROR","message":"Movie data is invalid","details":["genre is required"]}}
HTTP 400
```

PATCH `/movies/1` with `{"year":2001}` (no genre):

```json
{"id":1,"title":"Inception","year":2001,"genre":"Sci-Fi"}
HTTP 200
```

PATCH succeeded and `genre` stayed `"Sci-Fi"` — unchanged.

---

## Middleware

### What `express.json()` does, and what `req.body` is without it

`express.json()` is middleware that parses incoming request bodies with `Content-Type: application/json` and puts the result on `req.body`. Without it, `req.body` is `undefined`.

Real experiment — I commented out `app.use(express.json())`, restarted, and POSTed JSON:

Server log:

```text
EXPERIMENT req.body = undefined
POST /movies 400 8.264 ms - 142
```

Client response:

```json
{"error":{"code":"VALIDATION_ERROR","message":"Movie data is invalid","details":["title is required","year is required","genre is required"]}}
HTTP 400
```

So without `express.json()`, the server never sees the JSON fields — `req.body || {}` becomes `{}` and every required field is reported missing. I restored `express.json()` afterwards.

### What `next()` does; what happens if it is removed

`next()` hands control to the next middleware/route in the stack. Middleware runs for every request in the order it was registered, before routes if registered before them.

Real experiment — I enabled a logger middleware **without** `next()`:

```javascript
app.use(function noNextLogger(req, res, next) {
  console.log("NO-NEXT:", req.method, req.originalUrl);
});
```

Server log showed the middleware ran:

```text
NO-NEXT: GET /movies
```

…but the request never reached a route and no response was sent. `curl -m 3` timed out:

```text
HTTP 000 (curl exit: 28)
CURL TIMED OUT / FAILED
```

So removing `next()` (with no `res.send` either) makes the request hang forever. I removed the experiment middleware afterwards.

### Own simple logger vs Morgan

My simple logger:

```javascript
function simpleLogger(req, res, next) {
  console.log(req.method, req.originalUrl);
  next();
}
```

With both enabled, every request was logged twice — once plain, once by Morgan:

```text
GET /movies
GET /movies 200 6.329 ms - 177
GET /movies/1
GET /movies/1 200 0.751 ms - 57
POST /movies
POST /movies 201 0.534 ms - 52
PATCH /movies/1
PATCH /movies/1 200 0.323 ms - 57
```

After disabling the simple logger, Morgan alone logged each request once, with status code, response time and size:

```text
GET /movies 200 3.905 ms - 177
POST /movies 201 1.111 ms - 52
DELETE /movies/1 204 0.641 ms - -
DELETE /movies/2 204 0.138 ms - -
```

Morgan is more useful (status, timing, size) and is the standard choice; my logger was just a learning exercise.

### Why middleware order matters

- `express.json()` must run **before** routes, or `req.body` is undefined (proven above).
- The unknown-route handler must come **after** all routes, otherwise it would answer every request with 404 before routes get a chance.
- The error handler must be **last** — Express only calls it when an error is passed via `next(err)` or thrown, and it needs the final position to catch everything else.
- Registering both loggers double-logs every request, which is why the simple logger was disabled once Morgan worked.

---

## Testing

### Results table

All requests were executed with `curl` against `node app.js` on a fresh server start (run order matches `requests.http`).

| Test | Expected status | Actual status | Verified |
|------|-----------------|---------------|----------|
| GET /movies | 200 | 200 | yes |
| GET /movies/1 | 200 | 200 | yes |
| GET /movies/999 | 404 | 404 | yes |
| POST /movies valid (Arrival) | 201 | 201 | yes |
| POST /movies invalid | 400 | 400 | yes |
| GET /movies after create | 200 (4 movies) | 200 (4 movies) | yes |
| PUT /movies/1 valid | 200 | 200 | yes |
| PUT /movies/1 incomplete | 400 | 400 | yes |
| PATCH /movies/1 {"year":2000} | 200 | 200 | yes |
| PATCH /movies/1 invalid year | 400 | 400 | yes |
| PATCH /movies/999 | 404 | 404 | yes |
| GET /movies?genre=Thriller | 200 | 200 | yes |
| GET /movies?minYear=2010 | 200 | 200 | yes |
| GET /movies?genre=Sci-Fi&minYear=2000 | 200 | 200 | yes |
| GET /movies?genre=Western | 200 [] | 200 [] | yes |
| GET /movies?genre=Sci-Fi&minYear=2000&sort=year | 200 | 200 | yes |
| GET /movies?sort=title | 200 | 200 | yes |
| GET /movies?minYear=invalid | 400 | 400 | yes |
| GET /movies?sort=banana | 400 | 400 | yes |
| DELETE /movies/1 | 204 empty | 204 empty | yes |
| DELETE /movies/1 again | 404 | 404 | yes |
| GET /does-not-exist | 404 | 404 | yes |

### Evidence

**Successful requests:**

```text
GET /movies -> 200
[{"id":1,"title":"Inception","year":2010,"genre":"Sci-Fi"},{"id":2,"title":"The Matrix","year":1999,"genre":"Sci-Fi"},{"id":3,"title":"Parasite","year":2019,"genre":"Thriller"}]

POST /movies {"title":"Arrival","year":2016,"genre":"Sci-Fi"} -> 201
{"id":4,"title":"Arrival","year":2016,"genre":"Sci-Fi"}
```

**Invalid input (400 with details):**

```text
POST /movies {"title":"","year":"not a number"} -> 400
{"error":{"code":"VALIDATION_ERROR","message":"Movie data is invalid","details":["title must be a non-empty string","year must be a valid integer","genre is required"]}}
```

**Missing resource (404):**

```text
GET /movies/999 -> 404
{"error":{"code":"MOVIE_NOT_FOUND","message":"Movie not found"}}

PATCH /movies/999 {"year":2001} -> 404
{"error":{"code":"MOVIE_NOT_FOUND","message":"Movie not found"}}
```

**PUT, PATCH and DELETE:**

```text
PUT /movies/1 {"title":"Inception","year":2010,"genre":"Sci-Fi"} -> 200
{"id":1,"title":"Inception","year":2010,"genre":"Sci-Fi"}

PATCH /movies/1 {"year":2000} -> 200
{"id":1,"title":"Inception","year":2000,"genre":"Sci-Fi"}
```

**DELETE 204 with empty body** (`curl -i`):

```text
HTTP/1.1 204 No Content
X-Powered-By: Express
Date: Mon, 16 Nov 2026 13:08:41 GMT
Connection: keep-alive
Keep-Alive: timeout=5
```

No `Content-Type`, no body — confirmed empty.

**Delete-again 404:**

```text
DELETE /movies/1 (second time) -> 404
{"error":{"code":"MOVIE_NOT_FOUND","message":"Movie not found"}}
```

**Filtered collection:**

```text
GET /movies?genre=Thriller -> 200
[{"id":3,"title":"Parasite","year":2019,"genre":"Thriller"}]

GET /movies?genre=Western -> 200
[]
```

**Invalid query params:**

```text
GET /movies?minYear=invalid -> 400
{"error":{"code":"INVALID_QUERY","message":"minYear must be a valid integer"}}

GET /movies?sort=banana -> 400
{"error":{"code":"INVALID_QUERY","message":"sort must be 'year' or 'title'"}}
```

**Unknown route:**

```text
GET /does-not-exist -> 404
{"error":{"code":"ROUTE_NOT_FOUND","message":"The requested route does not exist"}}
```

**Sort does not mutate the original array** — after `?sort=title` returned Arrival, Inception, Parasite, The Matrix, a plain `GET /movies` still returned the original order (id 1, 2, 3, 4):

```text
GET /movies -> 200
[{"id":1,...},{"id":2,...},{"id":3,...},{"id":4,...}]
```

**Malformed JSON handled gracefully** (bonus check):

```text
POST /movies with body {invalid json -> 400
{"error":{"code":"VALIDATION_ERROR","message":"Invalid JSON body","details":["Expected property name or '}' in JSON at position 1 (line 1 column 2)"]}}
```

JSON error, not an HTML page — the `err.type === "entity.parse.failed"` branch works.

**Morgan terminal output** (real, from the full test run):

```text
GET /movies 200 4.905 ms - 177
GET /movies/1 200 0.668 ms - 57
GET /movies/999 404 0.490 ms - 64
POST /movies 201 0.520 ms - 55
POST /movies 400 0.414 ms - 169
GET /movies?genre=Thriller 200 0.530 ms - 60
GET /movies?minYear=invalid 400 0.209 ms - 78
GET /movies?sort=banana 400 0.183 ms - 77
DELETE /movies/1 204 0.297 ms - -
DELETE /movies/1 404 0.230 ms - 64
GET /does-not-exist 404 0.274 ms - 83
```

### Full requests.http content

```http
# Movie API — Week 2 requests
# Run top to bottom after a fresh `node app.js` start.
# Fresh state: id 1 Inception 2010 Sci-Fi, id 2 The Matrix 1999 Sci-Fi, id 3 Parasite 2019 Thriller.
# After POST, id 4 = Arrival exists. PUT/PATCH keep id 1. DELETE removes id 1 near the end.

### Get all movies
GET http://localhost:3000/movies

### Get one movie
GET http://localhost:3000/movies/1

### Get a missing movie
GET http://localhost:3000/movies/999

### Create a valid movie (becomes id 4)
POST http://localhost:3000/movies
Content-Type: application/json

{
  "title": "Arrival",
  "year": 2016,
  "genre": "Sci-Fi"
}

### Create an invalid movie
POST http://localhost:3000/movies
Content-Type: application/json

{
  "title": "",
  "year": "not a number"
}

### Get all movies after create (should include Arrival id 4)
GET http://localhost:3000/movies

### PUT replace movie 1 (full replacement, keeps id 1)
PUT http://localhost:3000/movies/1
Content-Type: application/json

{
  "title": "Inception",
  "year": 2010,
  "genre": "Sci-Fi"
}

### Invalid incomplete PUT (missing year and genre)
PUT http://localhost:3000/movies/1
Content-Type: application/json

{
  "title": "The Matrix"
}

### PATCH movie 1 (only year changes)
PATCH http://localhost:3000/movies/1
Content-Type: application/json

{
  "year": 2000
}

### PATCH with an invalid value
PATCH http://localhost:3000/movies/1
Content-Type: application/json

{
  "year": "not a number"
}

### PATCH on a missing movie
PATCH http://localhost:3000/movies/999
Content-Type: application/json

{
  "year": 2001
}

### Filter by genre
GET http://localhost:3000/movies?genre=Thriller

### Filter by minYear
GET http://localhost:3000/movies?minYear=2010

### Filter by genre and minYear
GET http://localhost:3000/movies?genre=Sci-Fi&minYear=2000

### Filter with no matches
GET http://localhost:3000/movies?genre=Western

### Filter + sort by year
GET http://localhost:3000/movies?genre=Sci-Fi&minYear=2000&sort=year

### Sort by title
GET http://localhost:3000/movies?sort=title

### Invalid minYear
GET http://localhost:3000/movies?minYear=invalid

### Invalid sort
GET http://localhost:3000/movies?sort=banana

### Delete movie 1 (204, no body)
DELETE http://localhost:3000/movies/1

### Delete the same movie again (404)
DELETE http://localhost:3000/movies/1

### Unknown route
GET http://localhost:3000/does-not-exist
```

---

## Joi concept

**How the Joi schema maps to my manual rules:** my `validateMovie` does by hand what a Joi schema does declaratively — e.g. `title: Joi.string().required()` maps to "title is required" + "title must be a non-empty string"; `year: Joi.number().integer().min(1888).max(currentYear+5)` maps to the integer/range check; `partial=true` maps to `.optional()` on every field (Joi's `patch`-style partial validation). Joi returns structured errors instead of my `errors` array of strings.

**Why schemas help with many resources/routes:** with many models, writing `if` checks per route gets repetitive and inconsistent. A schema per resource defines the rules once, and the same schema can be reused for POST, PUT and PATCH (via `partial` options), keeping validation uniform and easier to maintain.

---

## Reflection

- **Most important difference between PUT and PATCH:** PUT is a full replacement — the client must send the complete object and missing fields are an error. PATCH only changes the fields sent; everything else is preserved.
- **Why validate backend input:** clients can send anything — missing fields, wrong types, out-of-range values. Validation protects data integrity and gives the client a clear, consistent error instead of corrupting the collection.
- **Purpose of middleware:** middleware runs code for every request in order — parsing bodies (`express.json`), logging (Morgan), and handling errors/404s — keeping cross-cutting concerns out of the route handlers.
- **Why test unsuccessful requests:** errors are part of the API contract. Testing 400/404 responses proves validation and error handling actually work, not just the happy path.
- **The most challenging part:** [Edit to match your own experience] — for me it was getting the middleware experiments right (proving `req.body` is undefined without `express.json()` and that removing `next()` hangs the request) and keeping the in-memory state consistent across the ordered `requests.http` run.
- **The most important thing learned:** middleware order and `next()` control the whole request lifecycle — small mistakes there (missing `next()`, wrong handler order) break every request silently.

---

## Final checklist

- [x] All six endpoints implemented and tested with real requests
- [x] Query params `genre`, `minYear`, `sort` work; invalid values → 400 `INVALID_QUERY`
- [x] Original `movies` array never mutated by filtering/sorting (verified: `GET /movies` order unchanged after `?sort=title`)
- [x] `validateMovie` used exactly as specified; `req.body || {}` guards missing body
- [x] Consistent error format: `VALIDATION_ERROR`, `MOVIE_NOT_FOUND`, `INVALID_QUERY`, `ROUTE_NOT_FOUND`, `INTERNAL_SERVER_ERROR`
- [x] DELETE returns 204 with empty body (verified with `curl -i`); delete-again → 404
- [x] Malformed JSON → JSON 400 via `entity.parse.failed` check (verified)
- [x] Simple logger demonstrated, then disabled; Morgan `"dev"` logs each request once
- [x] `express.json()` removal experiment done and reverted; missing-`next()` hang experiment done and reverted
- [x] `requests.http` created, ordered to run top-to-bottom from fresh state
- [x] `.gitignore` excludes `node_modules`; local git repo committed
- [ ] GitHub repo pushed and link added — [PLACEHOLDER: needs to be pushed as public]
