# Backend Development — Week 1 Study Diary

**Student:** Abhay Singhal  
**Course:** Backend Development, 5 cu  
**Week:** 1

---

## Week exercises

### 1.1 Written answers to questions

**Development environment versions:**

```text
node --version
v24.11.0

npm --version
11.6.1

git --version
git version 2.52.0.windows.1
```

**VS Code features explored:** integrated terminal, extensions, JavaScript debugging, Source Control / Git integration.

**Extensions installed/checked:** REST Client, ESLint, Prettier.

**What problem does REST Client solve?**  
It lets you send HTTP requests directly from `.http` files inside VS Code, so you can test an API without leaving the editor or switching to Postman.

**What is the difference between ESLint and Prettier?**  
ESLint finds potential JavaScript problems and enforces code-quality rules, while Prettier automatically formats code so the style stays consistent.

**Which VS Code feature will be most useful when developing a backend?**  
The integrated terminal, because I can run the Node server, install packages, and use Git without leaving the editor.

**REST Client vs Postman:**  
REST Client is convenient because requests live in the repo as `.http` files, are easy to version with Git, and run with one click in VS Code. Postman is convenient because it has a visual UI, collections, environments, and is better for larger teams or complex API workflows. I prefer REST Client for this course because it keeps the API tests next to the code and is faster for simple request/response checks.

### 1.2 The first weekly exercises here, relevant code, explanations and screenshots

#### Exercise 2: Build Your First Movie REST API

**Project setup:**

```bash
mkdir movie-api
cd movie-api
npm init -y
npm install express
```

**Implementation description:**  
The API stores movies in an in-memory JavaScript array and exposes `GET /movies`, `GET /movies/:id`, `POST /movies`, `PATCH /movies/:id` and `DELETE /movies/:id`.

**Relevant code (`app.js`):**

```javascript
const express = require("express");

const app = express();
const PORT = 3000;

app.use(express.json());

let movies = [
  { id: 1, title: "Inception", director: "Christopher Nolan", year: 2010 },
  { id: 2, title: "The Matrix", director: "The Wachowskis", year: 1999 },
  { id: 3, title: "Parasite", director: "Bong Joon-ho", year: 2019 }
];

app.get("/movies", (req, res) => {
  res.status(200).json(movies);
});

app.get("/movies/:id", (req, res) => {
  const id = parseInt(req.params.id, 10);
  const movie = movies.find((m) => m.id === id);
  if (!movie) {
    return res.status(404).json({ error: "Movie not found" });
  }
  res.status(200).json(movie);
});

app.post("/movies", (req, res) => {
  const { title, director, year } = req.body;
  if (!title || !director || !year) {
    return res.status(400).json({ error: "title, director and year are required" });
  }
  const newId = movies.length > 0 ? Math.max(...movies.map((m) => m.id)) + 1 : 1;
  const newMovie = { id: newId, title, director, year };
  movies.push(newMovie);
  res.status(201).json(newMovie);
});

app.patch("/movies/:id", (req, res) => {
  const id = parseInt(req.params.id, 10);
  const index = movies.findIndex((m) => m.id === id);
  if (index === -1) {
    return res.status(404).json({ error: "Movie not found" });
  }
  const { title, director, year } = req.body;
  if (title !== undefined) movies[index].title = title;
  if (director !== undefined) movies[index].director = director;
  if (year !== undefined) movies[index].year = year;
  res.status(200).json(movies[index]);
});

app.delete("/movies/:id", (req, res) => {
  const id = parseInt(req.params.id, 10);
  const index = movies.findIndex((m) => m.id === id);
  if (index === -1) {
    return res.status(404).json({ error: "Movie not found" });
  }
  const [deleted] = movies.splice(index, 1);
  res.status(200).json(deleted);
});

app.listen(PORT, () => {
  console.log(`Movie API running on http://localhost:${PORT}`);
});
```

**Evidence that the API works** (all tests run with `curl` on `http://localhost:3000`):

**GET /movies:**

```text
curl -s -w "\nHTTP %{http_code}\n" http://localhost:3000/movies

Response:
[{"id":1,"title":"Inception","director":"Christopher Nolan","year":2010},{"id":2,"title":"The Matrix","director":"The Wachowskis","year":1999},{"id":3,"title":"Parasite","director":"Bong Joon-ho","year":2019}]
HTTP 200
```

**GET /movies/1:**

```text
curl -s -w "\nHTTP %{http_code}\n" http://localhost:3000/movies/1

Response:
{"id":1,"title":"Inception","director":"Christopher Nolan","year":2010}
HTTP 200
```

**GET /movies/999 (not found):**

```text
curl -s -w "\nHTTP %{http_code}\n" http://localhost:3000/movies/999

Response:
{"error":"Movie not found"}
HTTP 404
```

**POST /movies with valid data:**

```text
curl -s -w "\nHTTP %{http_code}\n" -X POST http://localhost:3000/movies -H "Content-Type: application/json" -d '{"title":"Blade Runner","director":"Ridley Scott","year":1982}'

Response:
{"id":4,"title":"Blade Runner","director":"Ridley Scott","year":1982}
HTTP 201
```

**POST /movies with missing data:**

```text
curl -s -w "\nHTTP %{http_code}\n" -X POST http://localhost:3000/movies -H "Content-Type: application/json" -d '{"director":"Nobody"}'

Response:
{"error":"title, director and year are required"}
HTTP 400
```

**Bonus PATCH and DELETE:**

```text
PATCH /movies/1 -> HTTP 200
DELETE /movies/3 -> HTTP 200
```

**What happened to the data after restarting the server?**  
After adding a movie, I stopped the Node.js server and started it again. The new movie was gone and the original three movies were back. Why? The movies are stored in a JavaScript array inside `app.js`. This array lives only in the server process memory. When the process stops, the memory is cleared. When the server restarts, the array is re-created from the hard-coded initial data. This is why a real database is needed for persistent storage.

**Problems encountered and solutions:**  
- Problem: The server had to be running before `curl` requests could be tested. Solution: Started `node app.js` in a separate terminal/background process.  
- Problem: Needed to verify data loss after restart. Solution: Killed the background server process, restarted it, and re-ran `GET /movies`.

#### Exercise 3: Test and Document Your REST API

Created `requests.http` in the `movie-api` folder so the API requests can be executed directly from VS Code with the REST Client extension.

**`requests.http` content:**

```http
### Get all movies
GET http://localhost:3000/movies

### Get movie by ID
GET http://localhost:3000/movies/1

### Movie that does not exist
GET http://localhost:3000/movies/999

### Create a new movie
POST http://localhost:3000/movies
Content-Type: application/json

{
  "title": "Blade Runner",
  "director": "Ridley Scott",
  "year": 1982
}

### Invalid movie
POST http://localhost:3000/movies
Content-Type: application/json

{
  "director": "Nobody"
}

### Update a movie
PATCH http://localhost:3000/movies/1
Content-Type: application/json

{
  "year": 2011
}

### Delete a movie
DELETE http://localhost:3000/movies/1
```

**Main API scenarios verified:**

```text
Request                  Expected         Actual
GET /movies              200 OK           200 OK
GET /movies/1            200 OK           200 OK
GET /movies/999          404 Not Found     404 Not Found
POST /movies valid       201 Created      201 Created
POST /movies missing     400 Bad Request  400 Bad Request
PATCH /movies/1          200 OK           200 OK
DELETE /movies/1         200 OK           200 OK
```

**REST Client vs Postman workflow preference:**  
I prefer REST Client for this course because the requests are stored in a `.http` file inside the project, can be committed to Git, and are quick to run from VS Code. Postman is still useful for building collections and sharing APIs with a team, but for a small learning project REST Client is simpler.

---

## Sources used with exercises

- Course exercise instructions (Week 1 handout)
- Express.js documentation: https://expressjs.com/
- REST Client VS Code extension documentation
- Node.js documentation: https://nodejs.org/docs
