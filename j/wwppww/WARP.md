`
# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.
``

Project overview
- This is a minimal Flask web app that demonstrates a genome assembly pipeline using a De Bruijn graph built with NetworkX.
- Primary files: app.py (application and domain logic), templates/result.html (UI to run the pipeline and display results), requirements.txt (dependencies).

Common commands
Environment setup (Windows PowerShell)
- Create venv:
  - py -m venv .venv
- Activate venv:
  - .\.venv\Scripts\Activate.ps1
- Install dependencies:
  - python -m pip install --upgrade pip
  - python -m pip install -r requirements.txt

Run the app
- Simple run (as written in app.py, binds on 0.0.0.0:5000):
  - python app.py
- Flask dev server with auto-reload and debugger:
  - $env:FLASK_APP = "app"
  - flask --app app run --debug --host 0.0.0.0 --port 5000
- Open in browser:
  - http://localhost:5000/

Dependencies
- Update or add packages:
  - python -m pip install <package>
- Freeze updates into requirements.txt:
  - python -m pip freeze > requirements.txt

Tests and linting
- No tests or lint configuration were found in the repository at the time of writing. If tests are later added, prefer running them via: python -m pytest

High-level architecture and flow
HTTP layer (Flask)
- Route: GET /
  - Parses query params: dna_length (default 100), read_length (25), n_reads (50), k (15)
  - Calls assemble_genome_workflow with these parameters
  - Renders templates/result.html with two objects:
    - result: { original_sequence, assembled_sequence, assembly_successful } OR { error }
    - params: echoes the input parameters for the UI

Domain workflow (Genome assembly)
- generate_random_dna(length):
  - Returns a random string of A/C/G/T of given length
- simulate_reads(sequence, read_length, n_reads):
  - Extracts n_reads substrings of length read_length from random start positions
- build_kmers(reads, k):
  - Slides a k-length window across each read to produce k-mers
- build_debruijn_graph(kmers):
  - Builds a directed De Bruijn graph where nodes are (k-1)-mers and edges connect prefix->suffix of each k-mer
- find_eulerian_path(graph):
  - Computes in/out-degrees, detects start/end imbalance
  - If imbalanced, temporarily adds an edge to compute an Eulerian circuit then rotates it to an Eulerian path
  - Otherwise computes an Eulerian circuit directly
- assemble_sequence_from_path(path):
  - Reconstructs sequence by walking the path and appending the last base of each successive node
- assemble_genome_workflow(dna_length, read_length, n_reads, k):
  - Orchestrates the above, returns the original and assembled sequences and a boolean heuristic assembly_successful (substring containment check). Errors are caught and returned as { error }

Presentation (Jinja template)
- templates/result.html
  - Displays a simple form to control parameters
  - Shows success/error state and textareas with original and assembled sequences
  - Tips to access via network (uses host 0.0.0.0 in app)

Operational notes
- No build step is required; this is a pure Python app.
- The server in app.py uses app.run(host="0.0.0.0", port=5000). For local-only access, you can override with the Flask CLI and omit --host 0.0.0.0.
- The repository contains a local .venv directory. Consider excluding it from indexing to reduce noise:
  - Create .warpindexingignore with:
    - .venv/

Files of interest
- app.py: All application logic and the single route
- templates/result.html: The UI form and result rendering
- requirements.txt: Dependency pins (Flask, networkx)
