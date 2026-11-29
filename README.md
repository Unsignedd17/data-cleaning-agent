# Data Cleaning Agent

An AI agent that cleans messy CSV files. You upload a file, the agent looks at it, decides how to fix each problem, and explains every decision it made.

## What problem does it solve?

Real data is messy: empty cells, columns that are mostly blank, wrong types. Cleaning it by hand is slow, and fixed rules can't tell that a column with 77% blanks should be dropped while a Name column should never be. This agent makes those decisions itself and keeps a written record.

## How it works

1. You upload a CSV file on the web page.
2. The program makes a short summary of the table: column types, empty cells, and a few sample rows.
3. The summary goes to an AI model (Google Gemini), which picks one action per problem column from a fixed list: `fill_median`, `fill_mode`, `fill_unknown`, `drop_column`.
4. The program checks each choice before doing it, then runs the matching pandas code.
5. The page shows the AI's plan, a report of what was done, and the cleaned file to download.

## Safety rules

The agent does not blindly trust the AI:

- The AI can only choose from a fixed menu of actions. It never writes or runs its own code.
- Median fill is allowed only on number columns.
- A column is dropped only if more than 50% of it is empty.
- Columns marked as protected by the user are never dropped.
- If the AI is busy, the program waits and retries up to 4 times.
- Every decision is written to a report.

## Tech stack

Python, pandas, Streamlit, Google Gemini API, python-dotenv, Git

## Screenshot

Upload page:

![Upload page](screenshots/upload.png)

The AI's plan and the report:

![Result](screenshots/result.png)


## How to run it

1. Install the tools:
```
   pip install -r requirements.txt
```
2. Get a free API key from Google AI Studio.
3. Create a file named `.env` in the project folder with this one line:
```
   GEMINI_API_KEY=your-key-here
```
4. In `app.py`, set the `MODEL` line to a Gemini model name available to your key.
5. Start the app:
```
   streamlit run app.py
```

## Tested on

The Titanic dataset (891 rows, 12 columns). The agent dropped Cabin (77% empty), filled Age with the median, and filled Embarked with the most common port, leaving zero empty cells.

## Limitations and next steps

- Filling empty cells with the median or most common value is a simple guess, not always the best one.
- Only CSV files are supported so far.
- Planned: smarter fills (for example, age based on ticket class), Excel support, and tests.