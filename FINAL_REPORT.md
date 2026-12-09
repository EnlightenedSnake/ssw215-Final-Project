# SSW 215 Final Report
## Project Overview & Repository Link
- My projects name is Chess Coach. My project is a chess application that allows a user to create a custom chess position and then ask AI what the best move is for a specific color along with the reasoning, along with viewing past chess positions that were already created. It is meant for chess users who want to understand the reasoning behind specfic moves and enhance their own skills using that knowleage. My GitHub repository URL is https://github.com/EnlightenedSnake/ssw215-Final-Project

## System Architecture & Tech Stack
My frontend consists of the UI including the "Ask Ai" button along with a drop down list of past chess configurations. When the user clicks either button the JS sends a fetch() call to the backend through Flask. The Backend either connects straight to the database(SQLite schema) to retrieve past chess configurations, or connects to the AI service(LLM + Pydantic schema) first to generate the best move and reasoning behind it, which then gets sent back to the backend which sends it to the frontend and database.

## Key Features & API Summary
- Core User Workflows 
    - User creates chess position using placeable chess pieces and choices what side's move it is -> User clicks "Ask AI What the Best move Is" button -> chess board configuration is sent to AI and AI outputs what the best move is and why -> Both the board position and the AI output get saved to SQLite database -> AI response is updated on user side.
    - User clicks on past chess configuration in drop down menu -> fetch() request is sent to app.py backend -> chessconfig request is sent to SQL database -> chess configuration data is sent back to frontend and is displayed on UI.
- REST Endpoint Table

| Endpoint | HTTP Verb | Status Code |
| :--- | :--- | :--- |
| / | GET | 200 OK -> "Chess configs have been received from database and frontend is updated"<br>500 Internal Server Error -> "Error when retrieving chess configs" |
| /api/chessboards | GET | 200 OK -> "Returns all saved chess configs ordered by ID"<br>500 Internal Server Error -> "Error when retrieving chess configs" |
| /api/chessboards | POST | 201 Created -> "Created a chessconfig with next available ID"<br>400 Bad Request "Invalid request" -> "Inputted chessconfig data was unable to be parsed as JSON"<br>400 Bad Request "Invalid chess configuration" -> "Chess configuration was not properly formatted when sent"<br>400 Bad Request "Unable to create chess configuration" -> "SQLite database rejected commit attempt"<br>400 Bad Request "Invalid move color" -> "The color inputted in the payload is not Black or White"<br>422 Unprocessable Content -> "The AI refused to output an answer"<br>504 Gateway Timeout -> "The AI's response timed out"<br>429 Too Many Requests -> "The user sent requests faster then allowed"<br>503 Service Unavailable -> "The AI web service is currently unavailable"<br>502 Bad Gateway -> "The AI has returned a malformed response"<br>500 Internet Server Error -> "Error when retrieving chess configs" |

## How to Run Locally
1. Clone my repository using https://github.com/EnlightenedSnake/ssw215-Final-Project.git
2. Install the latest version of python onto your computer.
3. Use "py -m pip install flask Flask-SQLAlchemy openai==3.49.0 python-dotenv" in the terminal to install the dependencies.
4. Rename the ".env.example" file to ".env" and paste your OpenAI API key right after the equals sign.
5. Make sure your OpenAI API key works by running "py check_key.py" and confirm you got an "OK" response.
4. In the terminal type "py app.py" to start the backend server and then go to localhost:5000 server that appears in the terminal.
5. You can now interact with the chess application, make a chessboard configuration, choose which color's turn it is, and click "Ask AI What the best move is!" and wait for the AI response to appear in the textbox.
6. If you want to see the JSON file for the database add "/api/chessboards" to the end of your localhost url.

## AI-Assisted Engineering Reflection
- AI helped tremendously in acclerating the time it took to code the program. It especially did well in creating the scaffolding for the backend and AI service. The AI didn't do as well when it came to refactoring, however, and required more close review and manual fixes then expected.  
- The AI got several things wrong, but the clearest examples was during Sprint 2 when I was switching to a SQLite database from a local JSON file storage. When I changed the SPEC.md and Copilot generated the code, when I reviewed the code I found that it had left in redundencies from the JSON file storage system. On every endpoint it would recheck the JSON file even thought it already saved the chessconfigs in projects_db array on initiation. Another error I found was the schema for the SQLite database initiated the id feild with a default=1 and when creating a new chessconfig to add to the db it would manually create the next id instead of relying on SQLites autoincremtation. 
- My final system grew beyond the provided course templates with its unique UI and the Pydantic schema for the LLM. The UI was unique because of specific elements including the chessboard which involved using a nested for loop to create 64 button elements and adding them to the DOM tree and the drop down list which is actually a div holding button elements. The Pydantic schema is different because, instead of a universal schema, the schema is created and it's feilds are constrained to the inputted information from the frontend. This allows for benefits such as the AI's output being unable to choose nonexistant chess pieces but is forced, by the schema, to choose one of the pieces actually on the chessboard. 