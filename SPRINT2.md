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
- The Chessconfig model MUST declare id as the primary key, chesspositions as db.String(120) with nullable=False and unique=True, and likes as db.Integer with default=0.
- The database MUST be created by db.create_all() inside an app.app_context() block when the server starts.
- init_seed_data() MUST insert the projects from projects_seed.json only when the projects table is empty, so restarting the server never duplicates rows.
- Any commit the database refuses MUST be followed by db.session.rollback(), and the route MUST return 400 with a JSON error rather than crashing.
- There MUST be an Author model with id as the primary key and name as db.String(80) with nullable=False.
- Project MUST have an author_id column that is a db.ForeignKey referencing the authors table, and MUST NOT allow a project without an author.
- Author MUST declare a db.relationship to Project with backref="author", so that a project can reach its author as project.author.
- init_seed_data() MUST create one author and attach every seeded project to it.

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

## 4. Acceptance Checklist
- [X] Chessboard UI remains unchanged from how it is currently.
- [X] Clicking on a chess piece allows user to click a chess square and it appears.
- [X] Middle clicking a placed chess piece removes it, while right clicking it selects the chess piece to place another one.
- [X] The buttons inside the "kingdependentbtns-container" div are disabled unless both colored kings are on the board.
- [X] Only one king of a color is allowed to be placed on the board, with the king piece being moved to the clicked chess square if attempted.
- [X] The button with classname "askaibtn" only works when either the button with classname "blacksmovebtn" or "whitesmovebtn" has been clicked.
- [X] Clicking the "askaibtn" creates a new chessconfig which is appended to the JSON database and returns a 201 status code when successful.
- [X] The DevTools Console shows no red errors.

## 5. Audit Protocol
- Inspect the generated code line by line with `git diff --staged` before committing.