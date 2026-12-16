# GitGraph — A Diff Algorithm and Merge Analysis Lab

GitGraph is a mini Git implementation and visual merge-analysis tool. It explores how different diff algorithms affect three-way merging and compares the results against Git's real behaviour using historical merge commits from the Flask repository.

## Project Goals

- Implement the Myers diff algorithm.
- Implement the Patience diff algorithm.
- Perform three-way merges using either algorithm.
- Replay historical merge commits from a real Git repository.
- Compare GitGraph's results against Git's automatic merge output and the final committed result.
- Visualize repository history and merge behaviour through a web dashboard.

## Architecture

| Component | Technology |
|---|---|
| Core engine | Python |
| Backend API | FastAPI |
| Frontend | React, TypeScript, Vite |
| Historical dataset | Flask Git repository |
| Testing | pytest and randomized fuzz testing |

## Implemented Features

- Git-like objects, trees and commits.
- Commit history and repository inspection.
- Myers diff implementation.
- Patience diff implementation.
- Three-way merge with conflict detection.
- Randomized diff testing against real Git.
- Historical merge replay.
- FastAPI endpoints for repository information and merge operations.
- React dashboard with repository overview, commit history, commit graph and Merge Lab.
- Historical replay results exposed through the backend API.

## Testing and Validation

The implementation has been tested using automated unit tests and randomized comparisons against real Git.

| Validation | Result |
|---|---|
| Automated unit tests | 14 passed |
| Myers randomized tests | 200/200 passed |
| Myers shortest edit count | Passed |
| Myers real Git comparison | Passed |
| Patience randomized tests | 200/200 passed |
| Patience old-file reconstruction | Passed |
| Patience new-file reconstruction | Passed |
| Patience Git edit-count comparison | 199/200 matched |

**Patience diff alignment note:** One randomized case produced a different edit count from Git's patience implementation. Both implementations reconstructed the original and modified files correctly. This demonstrates that different valid alignments and tie-breaking decisions can produce different edit scripts.

## Historical replay results

The latest historical replay analysed 200 selected merge commits from the Flask repository, comparing both algorithms against Git's automatic merge output and the final committed result.

The measurements below are file-level comparisons, not commit-level success counts.

| Measurement | Myers | Patience |
|---|---:|---:|
| Match against final committed result | 3,983 | 3,983 |
| Mismatch against final committed result | 3 | 3 |
| Conflict | 119 | 119 |
| Skipped | 1 | 1 |
| Error | 0 | 0 |
| Match against Git automatic merge | 3,986 | 3,986 |
| Matching conflict outcomes | 112 | 112 |
| Different conflict outcomes | 7 | 7 |

Both algorithms produced identical aggregate results in this replay. This does not establish that they behave identically on all repositories or inputs. The seven different conflict outcomes indicate cases where GitGraph's conflict classification differed from Git's automatic merge behaviour.

The experiment is based on a selected set of historical Flask merges and should not be interpreted as a universal benchmark.

### Comparison against the final committed result

| Measurement | Myers | Patience |
|---|---:|---:|
| Match | 3990 | 3990 |
| Mismatch | 3 | 4 |
| Conflict | 112 | 111 |
| Skipped | 1 | 1 |
| Error | 0 | 0 |

### Comparison against Git's automatic merge

| Measurement | Myers | Patience |
|---|---:|---:|
| Match | 3993 | 3993 |
| Matching conflict outcome | 112 | 111 |
| Different conflict outcome | 0 | 1 |
| Skipped | 1 | 1 |
| Error | 0 | 0 |

**Interpretation:** These are file-level measurements, not counts of successful commits. The final committed result can differ from Git's automatic merge because developers may manually resolve conflicts or make additional changes before committing.

The results provide a comparison of how the two diff algorithms behave on real historical merge data. They should not be interpreted as evidence that one algorithm is universally better.

## Running the Project

### Backend

From the project root:

```bash
source .venv/bin/activate
python3 -m uvicorn backend.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open:

http://localhost:5173

### Run Tests

From the project root:

```bash
python3 -m pytest tests/ -v
```

### Run Myers Fuzz Tests

```bash
python3 fuzz_myers.py
```

### Run Patience Fuzz Tests

```bash
python3 fuzz_patience.py
```

### Run Historical Replay

```bash
python3 historical_replay.py --limit 200
```

## Project Limitations

- GitGraph is an educational implementation, not a replacement for Git.
- Its merge behaviour is not guaranteed to reproduce every Git merge decision.
- Diff algorithms can produce different valid edit alignments.
- Historical merge results may include manual conflict resolutions or edits made after automatic merging.
- The historical evaluation is based on a selected set of Flask merge commits.
- The current commit graph displays a limited portion of repository history.

## Future Improvements

- Expand historical replay across additional repositories.
- Improve merge compatibility and conflict-region handling.
- Improve the interactive commit graph.
- Add more detailed visual side-by-side comparisons of Myers and Patience merge results.
- Publish reproducible benchmark results and a project demonstration.

## Repository

GitHub: https://github.com/hrishitha6/GitGraph