# Advanced Search for N-Queens

How do three search algorithms place queens on a chessboard? This interactive Python and Pygame project shows each move on a **4 × 4**, **8 × 8**, or **12 × 12** board.

The goal is to place one queen in every column so that no two share a row or diagonal. Each black circle represents a queen. The **attacks** counter counts conflicting pairs, so a solution needs both a full board and zero attacks.

<p align="center">
  <img src="n-queens.png" width="480" alt="The CSP solver has placed eight queens on an eight by eight board with zero attacking pairs.">
</p>

## Run the visualizer

Open a terminal in the project folder and run these commands. The quotes around the filename keep the parentheses intact.

```bash
python -m pip install -r requirements.txt
python "Advanced_Search(NQ).py"
```

Tested with Python 3.9.25 and Pygame 2.6.1. The app opens a 900 × 900 desktop window. Pygame draws the board and pieces directly.

## Try two starting positions

Select **4** and click all four squares in the top row. Choose **Steepest-Ascent**, then click **start**. Next, click **restart**, place four queens along the diagonal from top left to bottom right, and run the same algorithm again.

| Starting position | Attacking pairs after each move | Outcome |
| --- | --- | --- |
| Top row | 6 → 3 → 1 → 0 | Solved in three moves |
| Main diagonal | 6 → 4 → 2 | Stops at a local minimum |

Both positions begin with six conflicts. In the second run, moving any single queen within its column leaves at least two conflicts. Steepest-Ascent stops because it only accepts a move that reduces the count.

## Compare the algorithms

| Button | Starting board | How it searches |
| --- | --- | --- |
| **Steepest-Ascent** | Fill every column or click **randomize**. | Checks all moves within each queen's column and takes the largest reduction in attacks. |
| **Simulated Annealing** | Fill every column or click **randomize**. | Tries random moves. Early in the run, it can accept more conflicts, which can help it escape a local minimum. Watch the terminal for each decision. |
| **csp** | Start with an empty board. | Uses backtracking and forward checking. It chooses the column with the fewest remaining legal rows first (MRV). |

Select a board size, prepare the board, choose an algorithm, and click **start**. Clicking a different square in an occupied column moves its queen. To try the constraint satisfaction solver, click **restart**, **csp**, then **start**.

## Running tips

- Click **restart** before switching sizes during a search. Changing the size mid-run can interrupt the solver and close the app.
- For **csp**, use an empty board for reliable results. Conflicting preset queens can produce an incorrect solved status, and some unsolvable starting positions can leave the status at “Solving...”.
- For either local search method, fill all columns before starting each run. Try **randomize** for a new starting position if the search stops with conflicts remaining.
