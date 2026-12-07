# Data Cleaning Agent

An AI agent that cleans messy CSV files. You upload a file, the AI looks at it and plans the fixes, and the program checks every decision before carrying it out. Every action is written in a report.

## What problem does it solve?

Real data is messy: empty cells, columns that are mostly blank, and values in the wrong form. Fixed rules can't tell that a column with 77% blanks should be dropped, while an important column like Name should never be. This agent makes those decisions with an AI, then verifies them with safety rules and keeps a written record.

## Screenshots

Upload page:

![Upload page](screenshots/upload.png)

The AI's plan and the report:

![Result](screenshots/result.png)

## How it works

1. You upload a CSV file on the web page.
2. You can mark columns as protected, which means they must never be dropped.
3. The program makes a short summary of the table: column types, empty cells, percent empty, and a few sample rows.
4. The summary goes to an AI model (Google Gemini), which picks one action for each problem column from a fixed menu: `fill_median`, `fill_mode`, `fill_unknown`, `drop_column`.
5. The program checks each choice against the safety rules, then runs the matching pandas code.
6. The page shows the AI's plan, a report of what was done, the cleaned table, and a download button.

## Safety rules

The agent does not blindly trust the AI:

- The AI can only choose from a fixed menu of actions. It never writes or runs its own code.
- Median fill is allowed only on number columns.
- Most-common-value fill is refused on a completely empty column.
- A column is dropped only if more than 50% of it is empty.
- Protected columns are never dropped. They are filled instead and flagged for a manual check.
- A column name that the AI invents is ignored.
- An action that is not on the menu is skipped.
- The original data is never changed. The agent works on a copy.
- If the AI is busy, the program waits and retries up to 4 times.
- If the AI fails, the page shows a friendly message and a "Technical details" box with the real reason.
- Every decision is written to a report.

## Project structure

```
data-cleaning-agent/
    app.py              (Streamlit page, question, retries)
    cleaner.py          (safety rules and the cleaning)
    test_cleaner.py     (tests for the safety rules)
    titanic.csv         (sample dataset)
    requirements.txt    (tools needed to run the project)
    screenshots/        (pictures used in this README)
    .gitignore          (keeps the API key out of GitHub)
    README.md
```

`cleaner.py` is separate from `app.py` on purpose, so the safety rules can be tested without calling the AI or opening the web page.

## Tech stack

Python, pandas, Streamlit, Google Gemini API, python-dotenv, pytest, Git

## How to run it

1. Install the tools:

```
   pip install -r requirements.txt
```

2. Get a free API key from Google AI Studio.
3. Create a file named `.env` in the project folder with this one line, with no spaces and no quotes:

```
   GEMINI_API_KEY=your-key-here
```

4. In `app.py`, set the `MODEL` line to a Gemini model name that is available to your key.
5. Start the app:

```
   streamlit run app.py
```

The `.env` file stays on your computer and is never uploaded to GitHub.

## Run the tests

```
python -m pytest
```

The tests use a tiny made-up table and made-up plans, so they run in about a second and never call the AI. They check that:

- the median fills only number columns
- the most common value fills correctly, and is refused on a completely empty column
- a column is dropped only when more than 50% is empty
- a protected column is never dropped
- a column invented by the AI is ignored
- an action that is not on the menu is skipped
- the original table is never changed

## Tested on

The Titanic dataset (891 rows, 12 columns). With Cabin not protected, the agent dropped Cabin (77% empty), filled Age with the median, and filled Embarked with the most common port, leaving zero empty cells.

## Limitations and next steps

- Filling empty cells with the median or the most common value is a simple guess, not always the best one.
- The AI's choices can vary between runs. Temperature is set to 0 and the prompt includes a clear rule to keep them steady, but this is not a guarantee.
- The tests check that the rules are followed, not whether the AI's plan is the best one.
- Only CSV files are supported so far.
- Planned: smarter fills (for example, age based on ticket class), Excel support, and dropping only the empty rows for important columns.