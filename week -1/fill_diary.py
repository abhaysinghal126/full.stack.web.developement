from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import copy

TEMPLATE = "Study diary template Backend Development.docx"
OUTPUT = "Study diary Backend Development - Week 1 Filled.docx"

doc = Document(TEMPLATE)

# Helper to find paragraph by index
paras = doc.paragraphs

def insert_para_before(ref_index, text="", style="Normal", bold=False, italic=False,
                       font_name=None, font_size=None, alignment=None):
    ref = paras[ref_index]
    p = ref.insert_paragraph_before(text, style=style)
    if alignment is not None:
        p.alignment = alignment
    for run in p.runs:
        run.bold = bold
        run.italic = italic
        if font_name:
            run.font.name = font_name
        if font_size:
            run.font.size = Pt(font_size)
    return p

def insert_heading_before(ref_index, text, level=3):
    return insert_para_before(ref_index, text, style=f"Heading {level}", bold=True)

def insert_code_before(ref_index, code_text):
    lines = code_text.strip().split("\n")
    for line in lines:
        insert_para_before(ref_index, line if line else " ", style="No Spacing",
                           font_name="Consolas", font_size=9)

def insert_bullet_before(ref_index, text):
    p = insert_para_before(ref_index, text, style="List Number 2")
    return p

# Indices from template inspection:
# 24: Heading 2 'Written answers to questions'
# 27: Heading 2 'The first weekly exercises...'
# 46: Heading 1 'Week excercises'
# 57: Heading 'Sources used with exercises'
# 58: Caption 'List here all sources...'

# We will insert content before paragraph 27 (after 1.1 heading)
# and before paragraph 46 (after 1.2 heading)
# and append sources at end.

# ---------- Section 1.1: Written answers ----------
ref = 27

insert_heading_before(ref, "Exercise 1: Toolchain exploration", 3)
insert_para_before(ref, "Development environment versions (checked in VS Code terminal):", style="Normal", bold=True)
insert_code_before(ref, "node --version\nv24.11.0\n\nnpm --version\n11.6.1\n\ngit --version\ngit version 2.52.0.windows.1")
insert_para_before(ref, "")

insert_para_before(ref, "VS Code features explored:", style="Normal", bold=True)
insert_bullet_before(ref, "Integrated terminal")
insert_bullet_before(ref, "Extensions")
insert_bullet_before(ref, "JavaScript debugging")
insert_bullet_before(ref, "Source Control / Git integration")
insert_para_before(ref, "")

insert_para_before(ref, "Extensions installed/checked:", style="Normal", bold=True)
insert_bullet_before(ref, "REST Client")
insert_bullet_before(ref, "ESLint")
insert_bullet_before(ref, "Prettier")
insert_para_before(ref, "")

insert_heading_before(ref, "Short answers", 3)
insert_para_before(ref, "What problem does REST Client solve?", style="Normal", bold=True)
insert_para_before(ref, "It lets you send HTTP requests directly from .http files inside VS Code, so you can test an API without leaving the editor or switching to Postman.")
insert_para_before(ref, "")

insert_para_before(ref, "What is the difference between ESLint and Prettier?", style="Normal", bold=True)
insert_para_before(ref, "ESLint finds potential JavaScript problems and enforces code-quality rules, while Prettier automatically formats code so the style stays consistent.")
insert_para_before(ref, "")

insert_para_before(ref, "Which VS Code feature will be most useful when developing a backend?", style="Normal", bold=True)
insert_para_before(ref, "The integrated terminal, because I can run the Node server, install packages, and use Git without leaving the editor.")
insert_para_before(ref, "")

insert_heading_before(ref, "REST Client vs Postman", 3)
insert_para_before(ref, "REST Client is convenient because requests live in the repo as .http files, are easy to version with Git, and run with one click in VS Code.")
insert_para_before(ref, "Postman is convenient because it has a visual UI, collections, environments, and is better for larger teams or complex API workflows.")
insert_para_before(ref, "I prefer REST Client for this course because it keeps the API tests next to the code and is faster for simple request/response checks.")

# ---------- Section 1.2: First weekly exercises ----------
ref = 46

insert_heading_before(ref, "Exercise 2: Build Your First Movie REST API", 3)
insert_para_before(ref, "Project setup:", style="Normal", bold=True)
insert_code_before(ref, "mkdir movie-api\ncd movie-api\nnpm init -y\nnpm install express")
insert_para_before(ref, "")

insert_para_before(ref, "Implementation description:", style="Normal", bold=True)
insert_para_before(ref, "The API stores movies in an in-memory JavaScript array and exposes GET /movies, GET /movies/:id, POST /movies, PATCH /movies/:id and DELETE /movies/:id.")
insert_para_before(ref, "")

insert_heading_before(ref, "Relevant code (app.js)", 3)
insert_code_before(ref, open("week -1/movie-api/app.js", encoding="utf-8").read())
insert_para_before(ref, "")

insert_heading_before(ref, "Evidence that the API works", 3)
insert_para_before(ref, "All tests were run with curl while the server was running on http://localhost:3000.", style="Normal", italic=True)
insert_para_before(ref, "")

insert_para_before(ref, "GET /movies", style="Normal", bold=True)
insert_code_before(ref, 'curl -s -w "\\nHTTP %{http_code}\\n" http://localhost:3000/movies\n\nResponse:\n[{"id":1,"title":"Inception","director":"Christopher Nolan","year":2010},{"id":2,"title":"The Matrix","director":"The Wachowskis","year":1999},{"id":3,"title":"Parasite","director":"Bong Joon-ho","year":2019}]\nHTTP 200')
insert_para_before(ref, "")

insert_para_before(ref, "GET /movies/1", style="Normal", bold=True)
insert_code_before(ref, 'curl -s -w "\\nHTTP %{http_code}\\n" http://localhost:3000/movies/1\n\nResponse:\n{"id":1,"title":"Inception","director":"Christopher Nolan","year":2010}\nHTTP 200')
insert_para_before(ref, "")

insert_para_before(ref, "GET /movies/999 (not found)", style="Normal", bold=True)
insert_code_before(ref, 'curl -s -w "\\nHTTP %{http_code}\\n" http://localhost:3000/movies/999\n\nResponse:\n{"error":"Movie not found"}\nHTTP 404')
insert_para_before(ref, "")

insert_para_before(ref, "POST /movies with valid data", style="Normal", bold=True)
insert_code_before(ref, 'curl -s -w "\\nHTTP %{http_code}\\n" -X POST http://localhost:3000/movies -H "Content-Type: application/json" -d \'{"title":"Blade Runner","director":"Ridley Scott","year":1982}\'\n\nResponse:\n{"id":4,"title":"Blade Runner","director":"Ridley Scott","year":1982}\nHTTP 201')
insert_para_before(ref, "")

insert_para_before(ref, "POST /movies with missing data", style="Normal", bold=True)
insert_code_before(ref, 'curl -s -w "\\nHTTP %{http_code}\\n" -X POST http://localhost:3000/movies -H "Content-Type: application/json" -d \'{"director":"Nobody"}\'\n\nResponse:\n{"error":"title, director and year are required"}\nHTTP 400')
insert_para_before(ref, "")

insert_heading_before(ref, "Bonus: PATCH and DELETE", 3)
insert_code_before(ref, 'PATCH /movies/1 -> HTTP 200\nDELETE /movies/3 -> HTTP 200')
insert_para_before(ref, "")

insert_heading_before(ref, "What happened to the data after restarting the server?", 3)
insert_para_before(ref, "After adding a movie, I stopped the Node.js server and started it again. The new movie was gone and the original three movies were back.")
insert_para_before(ref, "Why? The movies are stored in a JavaScript array inside app.js. This array lives only in the server process memory. When the process stops, the memory is cleared. When the server restarts, the array is re-created from the hard-coded initial data. This is why a real database is needed for persistent storage.")
insert_para_before(ref, "")

insert_heading_before(ref, "Problems encountered and solutions", 3)
insert_bullet_before(ref, "Problem: The server had to be running before curl requests could be tested. Solution: Started node app.js in a separate terminal/background process.")
insert_bullet_before(ref, "Problem: Needed to verify data loss after restart. Solution: Killed the background server process, restarted it, and re-ran GET /movies.")
insert_para_before(ref, "")

insert_heading_before(ref, "Exercise 3: Test and Document Your REST API", 3)
insert_para_before(ref, "Created requests.http in the movie-api folder so the API requests can be executed directly from VS Code with the REST Client extension.", style="Normal")
insert_para_before(ref, "")

insert_heading_before(ref, "requests.http content", 3)
insert_code_before(ref, open("week -1/movie-api/requests.http", encoding="utf-8").read())
insert_para_before(ref, "")

insert_heading_before(ref, "Main API scenarios verified", 3)
insert_code_before(ref, "Request\t\t\t\tExpected\t\tActual\nGET /movies\t\t\t\t200 OK\t\t200 OK\nGET /movies/1\t\t\t\t200 OK\t\t200 OK\nGET /movies/999\t\t\t\t404 Not Found\t404 Not Found\nPOST /movies valid\t\t\t201 Created\t201 Created\nPOST /movies missing\t\t400 Bad Request\t400 Bad Request\nPATCH /movies/1\t\t\t200 OK\t\t200 OK\nDELETE /movies/1\t\t\t200 OK\t\t200 OK")
insert_para_before(ref, "")

insert_heading_before(ref, "REST Client vs Postman workflow preference", 3)
insert_para_before(ref, "I prefer REST Client for this course because the requests are stored in a .http file inside the project, can be committed to Git, and are quick to run from VS Code. Postman is still useful for building collections and sharing APIs with a team, but for a small learning project REST Client is simpler.")

# ---------- Sources ----------
# Append at end
sources = [
    "Course exercise instructions (Week 1 handout)",
    "Express.js documentation: https://expressjs.com/",
    "REST Client VS Code extension documentation",
    "Node.js documentation: https://nodejs.org/docs"
]
for src in sources:
    p = doc.add_paragraph(src, style="Normal")
    for run in p.runs:
        run.font.size = Pt(11)

doc.save(OUTPUT)
print(f"Saved filled study diary to {OUTPUT}")
