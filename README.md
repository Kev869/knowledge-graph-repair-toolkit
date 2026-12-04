# Knowledge Graph Repair Toolkit

A toolkit for detecting and repairing constraint violations in RDF-based knowledge
graphs, implementing subset and superset repair algorithms based on Abriola et al.
(2022), "On the Complexity of Finding Set Repairs for Data-Graphs."

## Prerequisites

- Python 3.9 or later. Download from [python.org](https://python.org)
  Windows users should ensure "Add Python to PATH" is checked during installation.

## Getting Started

1. Download and extract the toolkit zip file to a folder of your choice.
2. Open the extracted folder.
3. **Windows**: double-click `run.bat`.
   **Mac/Linux**: open a terminal in this folder and run `./run.sh`
   If you are running it for the first time you must run `chmod +x run.sh` before running `./run.sh`
4. The first run installs dependencies automatically and may take a minute or two.
5. Your default browser should open to `http://localhost:8501`. If it doesn't,
   copy the URL printed in the terminal into your browser manually.

## Using the Toolkit

1. **Upload** a knowledge graph in Turtle (`.ttl`) format.
2. **Select constraints** from the dropdown, configuring each one's parameters
   (edge labels, node type restriction, values, etc.).
3. **Choose repair mode** (Subset or Superset).
4. **Review** your configured constraints.
5. **Run repair** — this may take from milliseconds to several minutes
   depending on graph size, selected constraints and repair mode.
6. **View results** (violation counts, size/edge changes, runtime) and
   **download** the repaired graph as a `.ttl` file.

## Input Format Requirements

- Input must be a valid Turtle (`.ttl`) RDF file.
- Node types must be declared using standard `rdf:type` triples (or Turtle's
  `a` shorthand).
- Sample data can be found and be used as examples from the 'data' folder

## Stopping the Toolkit

Close the browser tab, then return to the terminal window and press `Ctrl+C`,
or simply close the window.

## Troubleshooting

- **Firewall/antivirus prompt on first launch**: expected — the toolkit starts
  a local server on your machine only; nothing is exposed to the internet.
  Click "Allow."
- **Browser doesn't open automatically**: check the terminal for a line like
  `Local URL: http://localhost:8501` and open it manually.
- **Recommended browsers**: Chrome or Firefox. Microsoft Edge has occasionally
  shown a "Failed to fetch dynamically imported module" error tied to cached
  frontend assets; if this occurs, try a hard refresh (Ctrl+Shift+R), a new
  browser tab, or a different browser.
