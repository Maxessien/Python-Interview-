# Python Interview

Preliminary Online Interview Test for Python Developer — **Bincom ICT Solutions / Bincom Dev Center**.

## Background
You have been provided with a web page showing the colors of dresses worn by Bincom staff throughout the week. Bincom is planning to produce T-shirts for staff and needs to decide which colors to use based on an analysis of the data presented on the web page.

The goal of this project is to parse the provided HTML page (`python_class_question.html`) and write a Python program that answers the analytical and programming tasks below.

## Requirements
* **Python:** 3.9 or later
* The default analysis and bonus tasks use only the Python standard library.
* PostgreSQL storage is optional and requires `psycopg2-binary`.

## Key Features & Tasks

1. **Mean Color:** Determine which color of shirt is the mean color.
2. **Mode Color:** Determine which color is mostly worn throughout the week.
3. **Median Color:** Determine which color is the median color.
4. **Variance *(Bonus)*:** Calculate the variance of the colors.
5. **Probability *(Bonus)*:** Calculate the probability that a randomly chosen color is **red**.
6. **Database Storage:** Save the colors and their frequencies into a **PostgreSQL** database.
7. **Recursive Search *(Bonus)*:** Write a recursive searching algorithm to search for a number entered by the user in a list of numbers.
8. **Binary to Base 10 Conversion:** Write a program that generates a random 4-digit number consisting of `0`s and `1`s and converts the generated number to base 10.
9. **Fibonacci Sequence:** Write a program to sum the first 50 numbers in the Fibonacci sequence.

## Setup & Usage

1. Clone the repository:
   ```bash
   git clone https://github.com/Maxessien/Python-Interview-.git
   cd Python-Interview-
   ```
2. Run the analysis:
   ```bash
   python main.py
   ```

   The program reads `python_class_question.html` by default. To use another file:
   ```bash
   python main.py --html path/to/colors.html
   ```

   The interactive recursive-search exercise can be run with:
   ```bash
   python main.py --interactive-search
   ```

3. To save daily color frequencies to PostgreSQL, install the optional driver:
   ```bash
   python -m pip install psycopg2-binary
   ```
   Then set either `DATABASE_URL`, or all of `PGHOST`, `PGDATABASE`, `PGUSER`,
   and `PGPASSWORD` (with optional `PGPORT`) before running `python main.py`.
   The program creates the `color_frequencies` table and replaces its contents
   with the current source data. PostgreSQL configuration errors are reported;
   without connection settings, no database connection is attempted.

4. Run the tests:
   ```bash
   python -m unittest discover -s tests
   ```

## Statistical interpretation

Colors are categories, so mean, median, and variance are calculated over the
weekly occurrence counts for each distinct color. The report shows the numeric
mean/median and any color whose count matches that value exactly; it does not
assign arbitrary numbers to color names. The red probability is the number of
red shirts divided by all recorded shirts. Variance is population variance.
