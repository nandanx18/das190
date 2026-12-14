=================================================================
  TRIE AUTOCOMPLETE ENGINE — FULL-STACK APPLICATION
=================================================================

PROJECT STRUCTURE
-----------------
Trie_Autocomplete_FullStack/
├── README.txt
├── backend/
│   └── server.py       (Python HTTP/JSON API + Trie data structure)
└── frontend/
    ├── index.html      (Search UI & Trie statistics panel)
    ├── style.css       (Clean responsive styling)
    └── app.js          (Fetch API client connecting frontend to backend)

HOW TO RUN
----------
1. Open a terminal and navigate to the backend folder:
   cd Trie_Autocomplete_FullStack/backend

2. Start the Python backend server (uses Python standard library only):
   python server.py

3. Open your browser and visit:
   http://127.0.0.1:5000

   (Note: server.py serves both the frontend files and the JSON API
   endpoints on port 5000, so no separate web server or CORS setup is needed.)

API ENDPOINTS (JSON)
--------------------
- GET  /api/autocomplete?q=<prefix>&limit=10
  Returns JSON list of matching words sorted by frequency.

- POST /api/insert
  Body: {"word": "example", "frequency": 1}
  Inserts a new word or increments frequency in the Trie.

- GET  /api/stats
  Returns total words and total Trie nodes.
