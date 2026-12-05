# SPRINT2: Chess Application P 

## 1. Purpose & Scope
- An chess application where the user makes a chess board position and then can ask an AI what the best move in their position is and why.
- Non-Goals: no multi-page routing.

## 2. Invariants & Negative Constraints
- All AI functions MUST NOT be added.
- All places where AI responses are needed MUST be replaced with an empty string.
- All CSS styling must remain unchanged.
- All styling MUST reside in `./style.css` (no inline style="..." attributes).
- All JavaScript MUST live in ./app.js. templates/index.html MUST NOT contain inline onclick attributes or any <script> block with code inside it.
- All chessboard positions and AI response data MUST live in a Python list of dictionaries named projects_db in app.py.
- templates/index.html MUST render one dropdown button per past chessboard configuration with a {% for %} loop.
- style.css and app.js MUST be linked with url_for('static', filename=...), never with a plain relative path.
- No Jinja syntax ({{ }} or {% %}) may appear in static/app.js. External script files are never processed by Flask.
- app.py MUST create the application with app = Flask(__name__), and MUST end with a block that runs it with debug=True when the file is executed directly.
- The pastchessboards route MUST return jsonify(...), never render_template.
- app.js MUST check response.ok before reading the response body.
- chessboards.json MUST be the only source of past chessboard positions and corrosponding AI response data. app.py and templates/index.html MUST NOT contain a hardcoded list of projects.
- The path to chessboards.json MUST be built from the location of app.py, not from a bare relative path.
- Every route that changes a chessconfig MUST write the whole list back to chessboards.json before it returns a response.
- chessboards.json MUST be written with json.dump(..., indent=2) so it stays readable in a diff.
- The create-chessconfig route MUST accept POST only, at the path /api/chessboards.
- The route MUST append the new chessboard and AI response to chessboards.json before it returns.
- The new chessconfig's id MUST be one higher than the largest id already in the file.
- All chessconfig data MUST live in a SQLite database managed by Flask-SQLAlchemy. app.py MUST NOT read or write chessboards.json at runtime, except when seeding an empty database.
- The Chessconfig model MUST declare id as the primary key with default=1, chesspositions as db.JSON with nullable=False, and airesponse as db.Text and nullable=False.
- The database MUST be created by db.create_all() inside an app.app_context() block when the server starts.
- init_seed_data() MUST insert the chessconfig from chessboards.json only when the chessconfig table is empty, so restarting the server never duplicates rows.
- Any commit the database refuses MUST be followed by db.session.rollback(), and the route MUST return 400 with a JSON error rather than crashing.
- there MUST NOT be a refresh_projects_db() function, instead there MUST be a all_chessconfigs() def function to centralize collection queries 
- All instances of .style.visibility or .style.pointerEvents in app.js MUST to be replaced with toggling a CSS class.
- request.get_json(silent=True) MUST be used to return a 400 JSON error instead of an HTML error page.
- the items instead the 12 chesspoisitions lists MUST be valiadted to be a valid square ID("a1"-"h8")
- @app.errorhhandler(404) and @app.errorhandler(500) MUST be implemented and used correctly
- The API key MUST be read from the environment with os.getenv("OPENAI_API_KEY"). It MUST NOT appear in any file that Git tracks.
- All contact with the AI provider MUST live in a new file, ai_service.py, beside app.py. app.py MUST NOT import the openai package.
- The OpenAI client MUST be created once, when ai_service.py is first imported, and reused — not created inside a route or on every request.
- The extraction MUST use a Pydantic model as the response format, so that the provider enforces the shape of the answer. The code MUST NOT inspect the model's reply with split(), a regular expression, or json.loads().
- The request MUST use temperature 0.1 or lower.
- The Pydantic model MUST restrict the piece_to_move feild to only pieces inside the chesspositions list.

## 3. UI Content & Interface Contract
- The page's orientation, sizes, and styling MUST remain untouched.
- The pastchessboard dropdown menu MUST contain an button that reads "Create a new position!" which MUST always remain at the top of the menu.
- Clicking the button MUST clear the chessboard on screen and allow the user to make a new chessboard configuration.
- Each chessconfig in projects_db MUST have the keys: id (an integer), chesspositions(a list of 12 lists containing the chesssquare id's for chess pieces), airesponse (string).
- Each rendered pastchessboard button MUST carry the attribute data-chessconfig-id holding that chessconfig's id.
- Visiting http://127.0.0.1:5000/ MUST serve the page, with one dropdown option per entry in projects_db.
- The HTML elements MUST retain their current classes so that the app.js functions work as previously.
- app.py MUST read chessboards.json and pass the resulting list to the template, so the page shows whatever the file currently contains.
- Clicking the button with classname "askaibtn" MUST POST {"chesspositions":...,"airesponse":""} to /api/chessboards, MUST put the airesponse into the "airesponsetxt" div, MUST hide the chess pieces grid and "kingdependbtn-container" div, and MUST create a new dropdown option for the new chessconfig in the dropdown menu without a page reload. 
- A successful create MUST return the new chessconfig as JSON with status code 201
- Clicking on one of the pastchessboard dropdown buttons MUST use the chesspositions key data to place the chess pieces to the exact chess squares they are supposed to go and MUST put the airesponse data into the div with classname "airesponsetxt" and MUST hide the chess pieces grid and "kingdependbtn-container" div.
- The page MUST still be rendered by Jinja from templates/index.html, with the chessconfig list coming from a database query.
- GET /api/chessboards MUST return every chessconfig as a JSON array with status code 200, built from each chessconfig's to_dict() method.
- Adding a chessconfig MUST both work exactly as it did previously, writing to the database instead of to a file.
- There must be a visible error message in the UI if a fetch() request fails.
- POST /api/chessboards MUST accept a JSON body containing {"chesspositions":...} only.
- Chesspositions MUST be transformed to include what piece is on the chess square using shorthand notiation(i.e "Kg4" for King on g4) 
- The extraction MUST produce three fields: piece_to_move, a string containing the shorthand notation of one existing piece contained in chesspositions; position_moved_to, the chess square the piece should be moved to; and explaination, one to two sentences explaining why the move provided is the best move in the scenerio.
- The new ai response MUST be contained in the preexisting airesponse column in the database.
- While the ai response is being generated the airesponsetxt textbox on the UI MUST say "Ai is thinking...".
- A successful chessconfig creation MUST return the generated ai response as JSON with status code 201, and the returned ai response MUST be automatically placed inside the airesponsetxt textbox.
- If the model refuses the request, the route MUST return 422. If the provider cannot be reached, the route MUST return 503. 
- If the Ai service times out, rate-limits, or returns malformed text, the route MUST return an appropiate HTTP error code and clear error message. 
- POST /api/chessboards MUST also include a color feild with either "Black" or "White" depending on which colors move button the user chose.
- The Ai MUST incorporate which colors move it is in it's decision making.
- The list of pieces in the prompt to the AI MUST include which color the piece is, and the format of the pieces when presented in the prompt should be in this model; "[Color] [Piece Type] on [Chess square]" to maximize accuracy.
- The app.py MUST use the existing chesspositions and color paylod to construct a FEN.
- The constructed FEN must be passed to the ai_service.py as part of the prompt.

## 4. Acceptance Checklist
- [X] Clicking the askaibtn causes the aireponsetxt textbox to say "Ai is thinking..." and then be replaced with the generated ai response.
- [X] Clicking the askaibtn creates an ai response describing which piece should be moved, where it should be moved, and why that move is the best.
- [X] The Pydantic model restricts the AI's response so that the piece_to_move feild can contain only pieces inside the chesspositions list.
- [X] The AI's prompt maximizes the chance that the output will be a legal move.
- [X] The OpenAI API Key is not pasted in any file that Git tracks.
- [X] Past code that was meant to subsitute for the non existant ai response is deleted.
- [ ] The frontends payload gets turned into a FEN before being sent to the ai_service.py to be used in the prompt. 

## 5. Audit Protocol
- Inspect the generated code line by line with `git diff --staged` before committing.