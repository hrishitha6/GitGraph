# GitGraph — A Git Merge Algorithm Lab

GitGraph is a mini Git implementation and interactive merge-analysis platform. It explores how different diff algorithms affect three-way merging and compares the results against real Git behaviour.

The project implements Git-inspired object storage, commit and tree handling, Myers diff, Patience diff, and three-way merging. It also replays historical merge commits from the Flask repository to evaluate the implementation against real-world merge results.

## Key Features

- **Git object storage:** Stores and reads Git-style objects, trees, and commits.
- **Commit history:** Explores repository commits and merge commits.
- **Myers diff:** Implements an edit-script algorithm that finds a shortest edit sequence.
- **Patience diff:** Uses unique matching lines and longest increasing subsequence techniques to identify changes.
- **Three-way merge:** Combines changes from two branches using a common base and identifies conflicts.
- **Historical replay:** Replays 100 genuine historical merge commits from Flask.
- **Git verification:** Compares GitGraph results with Git's automatic merge results and final committed merge trees.
- **Interactive dashboard:** Provides a React interface for repository exploration, merge experiments, and historical replay results.

## Technology Stack

| Component | Technology |
|---|---|
| Core engine | Python |
| Backend API | FastAPI |
| Frontend | React, TypeScript |
| Build tool | Vite |
| Testing | Pytest |
| Version-control reference | Git |

## Project Structure

```text
gitgraph/
├── backend/
│   └── main.py
├── engine/
│   ├── diff.py
│   ├── patience.py
│   └── three_way_merge.py
├── frontend/
│   └── src/
│       ├── App.tsx
│       └── App.css
├── tests/
├── results/
│   └── historical_replay_comparison.csv
├── fuzz_myers.py
├── fuzz_patience.py
├── historical_replay.py
├── merge_commits.txt
└── README.md
```

## Running the Project

### 1. Start the backend

Activate the Python virtual environment:

```bash
source .venv/bin/activate
```

Start FastAPI:

```bash
python3 -m uvicorn backend.main:app --reload
```

Backend documentation:

http://127.0.0.1:8000/docs

### 2. Start the frontend

Open another terminal:

```bash
cd frontend
npm run dev
```

Open:

http://localhost:5173

## Testing and Verification

Run the automated test suite:

```bash
python3 -m pytest tests/ -v
```

Run the Myers randomized tests:

```bash
python3 fuzz_myers.py
```

Run the Patience randomized tests:

```bash
python3 fuzz_patience.py
```

Build the frontend for production:

```bash
npm --prefix frontend run build
```

## Historical Merge Experiment

The historical replay experiment uses 100 genuine two-parent merge commits from the Flask repository.

For each merge, GitGraph compares its merge results against:

1. The final committed merge tree.
2. Git's automatic merge result.

The experiment evaluates both Myers and Patience algorithms.

### Experimental Results

The replay generated 4,584 file-level comparison records across both algorithms.

| Metric | Myers | Patience |
|---|---:|---:|
| Merge commits analysed | 100 | 100 |
| File comparisons | 2,292 | 2,292 |
| Matches with committed result | 2,222 | 2,222 |
| Mismatches with committed result | 2 | 2 |
| Conflicts | 68 | 68 |
| Matches with Git automatic merge | 2,224 | 2,224 |
| Matching conflicts with Git | 68 | 68 |
| Different conflict outcomes | 0 | 0 |

### Interpretation

Both implementations produced the same aggregate results in this experiment.

All 2,224 non-conflicting automatic-merge comparisons matched Git's automatic merge output, and all 68 conflict outcomes agreed with Git.

Two file-level results differed from the final committed merge tree. These differences are distinct from automatic-merge mismatches: a developer may manually modify a file while resolving or completing a merge.

These results describe the tested Flask history and should not be interpreted as proof that both algorithms behave identically on every repository or input.

## Randomized Testing

Both diff implementations were tested using 200 randomized input pairs.

**Myers**
- 200 randomized cases passed.
- Old and new file reconstruction passed.
- Shortest edit-count verification passed.
- Real Git comparison passed.

**Patience**
- 200 randomized cases passed.
- Old and new file reconstruction passed.
- 199 cases matched Git's edit count.
- One case produced a different edit count.

A different edit count does not necessarily indicate incorrect reconstruction. Diff algorithms can select different valid edit scripts, particularly when repeated lines or multiple valid alignments exist.

## Limitations

- Historical replay was conducted on a selected set of 100 genuine Flask merge commits, not every merge in the repository.
- The experiment uses the tested text-file merge workflow and does not establish complete compatibility with every Git feature.
- The two algorithms produced identical aggregate results in this particular historical sample.
- Patience diff had one edit-count difference against Git in randomized testing.
- The project is an educational and experimental implementation, not a replacement for Git.

## Conclusion

GitGraph demonstrates how Git-inspired object storage, diff algorithms, and three-way merging can be implemented and evaluated.

By combining randomized tests, real Git comparisons, historical merge replay, and an interactive interface, the project provides an experimental environment for studying merge behaviour and algorithm verification.