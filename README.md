#StudyTrack

A student management application with roster CRUD operations, sorting, searching, reporting, and an AI Helper module.


# Student Dashboard

This project is a beginner-friendly FastAPI full-stack application.

## Running the Application

1. Create and activate the Python virtual environment.
2. Install the dependencies from `backend/requirements.txt`.
3. Start the FastAPI application.
4. Open the application in the browser.

The API documentation is available through the FastAPI Swagger UI at `/docs`.




## Structure

- `backend/` - FastAPI server and database code
- `frontend/` - HTML, CSS, and JavaScript for the UI

## Run mode

This project uses a single-process run mode: the FastAPI backend serves the frontend static files from `frontend/`.

## Commands

From the `studytrack` folder:

```bash
# Activate the virtual environment (PowerShell)
& .\venv\Scripts\Activate.ps1

# Run the app with uvicorn
uvicorn backend.main:app --reload
```

Then open:

- `http://localhost:8000/`

## Seed and database setup

The app automatically creates the SQLite database file `studytrack.db` and tables on startup via `Base.metadata.create_all(bind=engine)`.

## API Endpoints

### Students

- `POST /students/`
  - Request body: `{"name": "string", "email": "string", "age": integer}`
  - Response body: `{"id": integer, "name": "string", "email": "string", "age": integer}`
  - Status: `201 Created`

- `GET /students/`
  - Query params: optional `?min_age=integer`
  - Response body: list of student objects

- `GET /students/sorted`
  - Query params: optional `?by=age` or `?by=name`
  - Response body: list of student objects sorted by the requested field

- `GET /students/search`
  - Query params: required `?name=exact student name`
  - Response body: single student object on match
  - Status: `404 Not Found` if the name is not in the roster

- `GET /students/report`
  - Query params: optional `?min_age=integer`
  - Response body: `{"report": "<multiline string>", "count_meeting_min_age": integer}`

- `POST /assistant/summarize`
  - Request body: `{"text": "string"}`
  - Response body: `{"topic": "string", "key_points": ["string"], "difficulty": "easy|medium|hard"}`

- `GET /assistant/search`
  - Query params: `?query=string`
  - Response body: list of objects with `id`, `text`, and `score`

- `GET /students/{student_id}`
  - Response body: single student object

## Example Requests

- `GET /students/sorted?by=age`
  - Response body:
    ```json
    [
      {"id": 4, "name": "Farhan Sheikh", "email": "farhan.sheikh@example.com", "age": 18},
      {"id": 2, "name": "Rohan Mehta", "email": "rohan.mehta@example.com", "age": 19},
      {"id": 7, "name": "Meera Joshi", "email": "meera.joshi@example.com", "age": 20},
      {"id": 5, "name": "Priya Iyer", "email": "priya.iyer@example.com", "age": 21},
      {"id": 1, "name": "Aditi Rao", "email": "aditi.rao@example.com", "age": 22},
      {"id": 6, "name": "Devansh Gupta", "email": "devansh.gupta@example.com", "age": 23},
      {"id": 8, "name": "Sameer Khan", "email": "sameer.khan@example.com", "age": 24},
      {"id": 3, "name": "Kavya Nair", "email": "kavya.nair@example.com", "age": 25}
    ]
    ```

- `GET /students/search?name=Priya%20Iyer`
  - Response body:
    ```json
    {"id": 5, "name": "Priya Iyer", "email": "priya.iyer@example.com", "age": 21}
    ```

- `GET /students/search?name=Unknown%20Student`
  - Status: `404 Not Found`
  - Response body:
    ```json
    {"detail": "Student not found"}
    ```

- `GET /students/report?min_age=21`
  - Response body:
    ```json
    {
      "report": "[Age 22] Aditi Rao <aditi.rao@example.com>\n[Age 25] Kavya Nair <kavya.nair@example.com>\n[Age 21] Priya Iyer <priya.iyer@example.com>\n[Age 23] Devansh Gupta <devansh.gupta@example.com>\n[Age 24] Sameer Khan <sameer.khan@example.com>",
      "count_meeting_min_age": 5
    }
    ```

- These endpoints are served from the same FastAPI application launched with `uvicorn backend.main:app --reload`.

### Additional endpoints

- `POST /assistant/summarize`
  - Request body: `{"text": "string"}`
  - Response body: `{"topic": "string", "key_points": ["string"], "difficulty": "easy|medium|hard"}`

- `GET /students/{student_id}/course-count`
  - Response body: `{"student_id": integer, "course_count": integer}`
  - The course count is computed as a database aggregate using SQLAlchemy `func.count(Course.id)` with `scalar()`, rather than fetching all courses and using Python `len()`.

- `PATCH /students/{student_id}`
  - Request body: partial student fields, e.g. `{"name": "string"}` or `{"age": integer}`
  - Response body: updated student object

- `DELETE /students/{student_id}`
  - Status: `204 No Content`

### Courses

- `POST /courses/`
  - Request body: `{"course_name": "string", "credits": integer, "student_id": integer}`
  - Response body: `{"id": integer, "course_name": "string", "credits": integer, "student_id": integer}`
  - Status: `201 Created`

- `GET /courses/`
  - Response body: list of course objects

- `GET /courses/{course_id}`
  - Response body: single course object

- `PATCH /courses/{course_id}`
  - Request body: partial course fields
  - Response body: updated course object

- `DELETE /courses/{course_id}`
  - Status: `204 No Content`

## Notes

- Insertion Sort is `O(n²)` in the worst case because each new student may need to be compared and shifted past every element already in the sorted portion, producing nested comparisons and moves.
- The best case is `O(n)` when the data is already ordered, because each student only needs one comparison before it can stay in place and the inner shifting loop never runs.
- Binary Search requires the list to be sorted by the search field because it decides whether to search left or right based on ordered comparisons, and that logic only works if the values are in sorted order.
- CORS is configured to allow `http://localhost:5500` explicitly.
- Frontend fetch calls can use relative URLs like `/students/` because the frontend is served from the same server.

## AI Helper

The AI Helper provides:
- Note summarization
- Semantic search over study notes



## AI Helper Prompt Example

When `AI_MODE=real`, the backend could use a real LLM. The prompt to structure the response would be:

"""
Task: Convert raw study notes into a fixed JSON object with exactly these keys: `topic`, `key_points`, and `difficulty`.

Context: The input is a block of study notes in plain text. The response must not include any extra keys or metadata.

Constraints:
- Always return JSON only.
- Use exactly these keys: `topic`, `key_points`, `difficulty`.
- `topic` should be a single string describing the main subject.
- `key_points` should be a JSON array of up to 3 sentences extracted from the input.
- `difficulty` should be one of `easy`, `medium`, or `hard`.
- Do not include any explanatory text outside the JSON object.

Output format:
{
  "topic": "<short topic string>",
  "key_points": ["<sentence 1>", "<sentence 2>", "<sentence 3>"],
  "difficulty": "easy|medium|hard"
}

Study notes:
<raw notes here>
"""

## AI Mode Used for Grading

This project was graded using the `mock` mode implementation only. No real API provider or external endpoint is configured in the repository, and no API key has been committed anywhere in this codebase.
