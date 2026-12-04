# To-Do List

A Python command-line task manager that stores task lists in a JSON file and supports user-specific task collections.

## Current concepts
- Adding and viewing tasks
- Tracking completion status
- Recording task creation dates
- Persisting user task lists with JSON
- Working with Python classes and file handling

## Repository contents
- `to_do.py` — command-line application.
- `listdoc.json` — JSON persistence file.
- `todo/` — supporting project directory.

## Requirements
- Python 3.10 or later recommended.

## Run
    python to_do.py

Follow the prompts in the terminal. The application uses a local JSON file for persistence.

## Data note
The JSON file may contain locally entered task information. Use synthetic sample data before sharing the repository publicly, and avoid committing personal information.

## Suggested engineering improvements
- Separate task operations from terminal input/output.
- Validate task identifiers and JSON structure.
- Use pathlib and explicit file error handling.
- Add unit tests for add, complete, delete, and persistence behaviour.
- Follow PEP 8 naming conventions.

## Author
Prince Ofuru Solomon — [GitHub](https://github.com/So-Prince)

*Educational command-line project; check the current source for supported commands and known limitations.*