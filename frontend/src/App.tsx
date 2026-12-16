
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

type Commit = {
  id: string
  hash: string
  message: string
  author: string
  time: string
  parents: string[]
  type: string
}

type Branch = {
  name: string
  commit: string
  message: string
}

type RepositorySummary = {
  repository: string
  total_commits: number
  branches: number
  merge_commits: number
  branch_names: string[]
}

type MergeResult = {
  conflict: boolean
  merged: string[] | null
}

type MergeResponse = {
  myers: MergeResult
  patience: MergeResult
  same_result: boolean
}


type ReplayAlgorithmStats = {
  total_files: number
  committed_results: Record<string, number>
  git_auto_results: Record<string, number>
}

type ReplayRow = {
  algorithm: string
  commit: string
  file: string
  status: string
  git_auto_status: string
  reason: string
}

type ReplayResponse = {
  total_files: number
  total_commits: number
  algorithms: {
    myers: ReplayAlgorithmStats
    patience: ReplayAlgorithmStats
  }
  results: ReplayRow[]
}


function App() {
  // Repository data
  const [summary, setSummary] = useState<RepositorySummary | null>(null)
  const [commits, setCommits] = useState<Commit[]>([])
  const [branches, setBranches] = useState<Branch[]>([])
  const [dashboardLoading, setDashboardLoading] = useState(true)
  const [dashboardError, setDashboardError] = useState('')

  // Merge Lab inputs
  const [base, setBase] = useState('Apple\nBanana\nOrange')
  const [ours, setOurs] = useState('Apple\nBanana\nMango\nOrange')
  const [theirs, setTheirs] = useState('Apple\nBanana\nOrange\nGrapes')

  // Merge Lab results
  const [result, setResult] = useState<MergeResponse | null>(null)
  const [mergeLoading, setMergeLoading] = useState(false)
  const [mergeError, setMergeError] = useState('')

const [replay, setReplay] = useState<ReplayResponse | null>(null)
const [replayLoading, setReplayLoading] = useState(true)
const [replayError, setReplayError] = useState('')


  // Load actual repository data when the dashboard opens
  useEffect(() => {
    const loadRepositoryData = async () => {
      setDashboardLoading(true)
      setDashboardError('')

      try {
        const [summaryResponse, commitsResponse, branchesResponse] =
          await Promise.all([
            fetch(`${API_URL}/repository/summary`),
            fetch(`${API_URL}/repository/commits`),
            fetch(`${API_URL}/repository/branches`),
          ])

        if (!summaryResponse.ok || !commitsResponse.ok || !branchesResponse.ok) {
          throw new Error('Could not load repository data. Check the backend.')
        }

        const summaryData = await summaryResponse.json()
        const commitsData = await commitsResponse.json()
        const branchesData = await branchesResponse.json()

        setSummary(summaryData)
        setCommits(commitsData.commits ?? [])
        setBranches(branchesData.branches ?? [])
      } catch (error) {
        setDashboardError(
          error instanceof Error ? error.message : 'Something went wrong.'
        )
      } finally {
        setDashboardLoading(false)
      }
    }

    loadRepositoryData()
  }, [])

useEffect(() => {
  const loadHistoricalReplay = async () => {
    setReplayLoading(true)
    setReplayError('')

    try {
      const response = await fetch(`${API_URL}/historical-replay`)

      if (!response.ok) {
        throw new Error(`Historical Replay API error: ${response.status}`)
      }

      const data: ReplayResponse = await response.json()
      setReplay(data)
    } catch (error) {
      setReplayError(
        error instanceof Error
          ? error.message
          : 'Could not load historical replay results.'
      )
    } finally {
      setReplayLoading(false)
    }
  }

  loadHistoricalReplay()
}, [])

  // Run the two merge algorithms through the FastAPI backend
  const runMerge = async () => {
    setMergeLoading(true)
    setMergeError('')
    setResult(null)

    try {
      const response = await fetch(`${API_URL}/merge`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          base: base.split('\n'),
          ours: ours.split('\n'),
          theirs: theirs.split('\n'),
        }),
      })

      if (!response.ok) {
        throw new Error(`Merge API error: ${response.status}`)
      }

      const data: MergeResponse = await response.json()
      setResult(data)
    } catch (error) {
      setMergeError(
        error instanceof Error ? error.message : 'Something went wrong.'
      )
    } finally {
      setMergeLoading(false)
    }
  }

  const currentBranch = branches[0]?.name ?? 'No branches'

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">G</div>
          <span>GitGraph</span>
          <span className="brand-version">BETA</span>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="nav">
          <a className="nav-item active" href="#overview">
            <span>◈</span> Overview
          </a>
          <a className="nav-item" href="#history">
            <span>⑂</span> Commit History
          </a>
          <a className="nav-item" href="#merge-lab">
            <span>⚒</span> Merge Lab
          </a>
          <a className="nav-item" href="#replay">
            <span>↻</span> Historical Replay
          </a>
        </nav>

        <div className="sidebar-label repository-label">REPOSITORY</div>

        <div className="repo-card">
          <div className="repo-icon">⌘</div>
          <div>
            <strong>{summary?.repository ?? 'Loading...'}</strong>
            <small>{currentBranch}</small>
          </div>
          <span className="status-dot" />
        </div>

        <div className="sidebar-bottom">
          <div className="avatar">H</div>
          <div>
            <strong>Developer</strong>
            <small>Local workspace</small>
          </div>
          <span className="settings">⚙</span>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> <strong>Overview</strong>
          </div>

          <div className="topbar-right">
            <span className="connection">
              <i /> Engine connected
            </span>
            <button className="repo-button">
              ⌘ &nbsp; {summary?.repository ?? 'Repository'} &nbsp;⌄
            </button>
          </div>
        </header>

        <div className="content" id="overview">
          <section className="welcome">
            <div>
              <div className="eyebrow">GIT ANALYSIS WORKSPACE</div>
              <h1>Repository overview</h1>
              <p>
                Explore commit history, inspect branches, and investigate merge
                behaviour.
              </p>
            </div>
            <button className="primary-button">
              ＋ Import repository
            </button>
          </section>

          {dashboardError && (
            <div className="comparison-note">
              Could not load repository information: {dashboardError}
            </div>
          )}

          <section className="stats">
            <div className="stat-card">
              <span className="stat-label">TOTAL COMMITS</span>
              <strong>
                {dashboardLoading ? '...' : summary?.total_commits ?? 0}
              </strong>
              <small>Across all branches</small>
            </div>

            <div className="stat-card">
              <span className="stat-label">BRANCHES</span>
              <strong>
                {dashboardLoading ? '...' : summary?.branches ?? 0}
              </strong>
              <small>
                {summary?.branch_names?.length ?? 0} branch names available
              </small>
            </div>

            <div className="stat-card">
              <span className="stat-label">MERGE COMMITS</span>
              <strong>
                {dashboardLoading ? '...' : summary?.merge_commits ?? 0}
              </strong>
              <small>Available for analysis</small>
            </div>

            <div className="stat-card">
              <span className="stat-label">MERGE ALGORITHMS</span>
              <strong className="algorithm-value">2</strong>
              <small>Myers · Patience</small>
            </div>
          </section>

          <section className="panel commit-panel" id="history">
            <div className="panel-heading">
              <div>
                <h2>Commit history</h2>
                <p>Recent activity in this repository</p>
              </div>
              <span className="commit-count">
                Showing {commits.length} recent commits
              </span>
            </div>

            <div className="branch-legend">
              {branches.map((branch) => (
                <span key={branch.name}>
                  <i className="legend-main" /> {branch.name}
                </span>
              ))}
            </div>

            <div className="commit-list">
              {dashboardLoading ? (
                <p>Loading commit history...</p>
              ) : commits.length === 0 ? (
                <p>No commits found.</p>
              ) : (
                commits.map((commit, index) => (
                  <div className="commit-row" key={commit.hash || commit.id}>
                    <div className="graph-column">
                      <div
                        className={`graph-node ${
                          commit.type === 'merge' ? 'merge-node' : ''
                        }`}
                      />
                      {index !== commits.length - 1 && (
                        <div className="graph-line" />
                      )}
                    </div>

                    <div className="commit-info">
                      <strong>{commit.message}</strong>
                      <div className="commit-meta">
                        <code>{commit.id}</code>
                        <span>{commit.author}</span>
                        <span>{commit.time}</span>
                      </div>
                    </div>

                    

                    {commit.type === 'merge' && (
                      <span className="merge-tag">MERGE</span>
                    )}
                  </div>
                ))
              )}
            </div>
          </section>

          

<section className="merge-section" id="merge-lab">
  <div className="panel algorithm-panel">
    <div className="merge-lab-heading">
      <div>
        <div className="eyebrow">CORE FEATURE</div>
        <h2>Merge Lab</h2>
        <p>
          Compare how Myers and Patience handle the same three-way merge.
        </p>
      </div>
      <span className="experimental-tag">LIVE ENGINE</span>
    </div>

    <div className="merge-inputs">
      <label>
        <span>BASE VERSION</span>
        <textarea value={base} onChange={(event) => setBase(event.target.value)} rows={6} />
        <small>Original version</small>
      </label>

      <label>
        <span>OUR VERSION</span>
        <textarea value={ours} onChange={(event) => setOurs(event.target.value)} rows={6} />
        <small>Your branch changes</small>
      </label>

      <label>
        <span>THEIR VERSION</span>
        <textarea value={theirs} onChange={(event) => setTheirs(event.target.value)} rows={6} />
        <small>Other branch changes</small>
      </label>
    </div>

    <div className="merge-actions">
      <button
        className="primary-button"
        onClick={runMerge}
        disabled={mergeLoading}
      >
        {mergeLoading ? 'Running comparison...' : 'Run merge comparison →'}
      </button>
      <span>Both algorithms use the same input.</span>
    </div>

    {mergeError && (
      <div className="comparison-note">{mergeError}</div>
    )}

    {result && (
      <>
        <div className="results-heading-row">
          <h2 className="results-heading">Merge results</h2>
          <span className="results-subtitle">Myers vs Patience</span>
        </div>

        <div className="algorithm-cards">
          {(
            [
              ['Myers', result.myers],
              ['Patience', result.patience],
            ] as [string, MergeResult][]
          ).map(([name, merge]) => (
            <div className="algorithm-card" key={name}>
              <div className="algorithm-top">
                <span className={`algorithm-dot ${name === 'Myers' ? 'myers-dot' : 'patience-dot'}`} />
                {name}
              </div>

              <strong>
                {merge.conflict ? 'Merge conflict' : 'Merge successful'}
              </strong>

              <small>
                {merge.conflict
                  ? 'The changes could not be merged automatically.'
                  : 'The changes were merged successfully.'}
              </small>

              {merge.merged && (
                <pre className="merged-output">
                  {merge.merged.join('\n')}
                </pre>
              )}
            </div>
          ))}
        </div>

        <div className="comparison-note">
          {result.same_result
            ? 'ⓘ Both algorithms produced the same result.'
            : 'ⓘ The algorithms produced different results.'}
        </div>
      </>
    )}
  </div>
</section>

          
<section className="panel replay-panel" id="replay">
  <div className="panel-heading replay-heading">
    <div>
      <div className="eyebrow">EXPERIMENTAL RESULTS</div>
      <h2>Historical Replay</h2>
      <p>
        Comparing GitGraph's merge algorithms against real historical
        merge commits.
      </p>
    </div>
    {replay && (
      <span className="experimental-tag">
        {replay.total_commits} COMMITS ANALYSED
      </span>
    )}
  </div>

  {replayLoading ? (
    <p className="replay-message">Loading historical experiment results...</p>
  ) : replayError ? (
    <div className="comparison-note">
      Could not load historical replay: {replayError}
    </div>
  ) : replay ? (
    <>
      <div className="replay-overview">
        <div className="replay-stat">
          <small>MERGE COMMITS</small>
          <strong>{replay.total_commits}</strong>
        </div>
        <div className="replay-stat">
          <small>FILE COMPARISONS</small>
          <strong>{replay.total_files}</strong>
        </div>
        <div className="replay-stat">
          <small>ALGORITHMS</small>
          <strong>2</strong>
        </div>
      </div>

      <div className="replay-algorithms">
        {(
          [
            ['Myers', replay.algorithms.myers],
            ['Patience', replay.algorithms.patience],
          ] as [string, ReplayAlgorithmStats][]
        ).map(([name, stats]) => (
          <div className="replay-algorithm-card" key={name}>
            <div className="algorithm-top">
              <span
                className={`algorithm-dot ${
                  name === 'Myers' ? 'myers-dot' : 'patience-dot'
                }`}
              />
              {name}
            </div>

            <div className="replay-metric">
              <span>Matches committed result</span>
              <strong>{stats.committed_results.MATCH ?? 0}</strong>
            </div>
            <div className="replay-metric">
              <span>Mismatches</span>
              <strong>{stats.committed_results.MISMATCH ?? 0}</strong>
            </div>
            <div className="replay-metric">
              <span>Conflicts</span>
              <strong>{stats.committed_results.CONFLICT ?? 0}</strong>
            </div>

            <div className="replay-divider" />

            <div className="replay-metric">
              <span>Matches Git automatic merge</span>
              <strong>{stats.git_auto_results.MATCH ?? 0}</strong>
            </div>
            <div className="replay-metric">
              <span>Matching conflicts with Git</span>
              <strong>{stats.git_auto_results.MATCH_CONFLICT ?? 0}</strong>
            </div>
            <div className="replay-metric">
              <span>Different conflict outcomes</span>
              <strong>{stats.git_auto_results.DIFFERENT_CONFLICT ?? 0}</strong>
            </div>
          </div>
        ))}
      </div>

      <div className="replay-table-heading">
        <div>
          <h3>File-level comparison</h3>
          <p>Individual results from the historical replay experiment.</p>
        </div>
        <span>{replay.results.length} records</span>
      </div>

      <div className="replay-table-wrap">
        <table className="replay-table">
          <thead>
            <tr>
              <th>Algorithm</th>
              <th>Commit</th>
              <th>File</th>
              <th>Committed result</th>
              <th>Git automatic merge</th>
            </tr>
          </thead>
          <tbody>
            {replay.results.slice(0, 30).map((row, index) => (
              <tr key={`${row.algorithm}-${row.commit}-${row.file}-${index}`}>
                <td>{row.algorithm}</td>
                <td><code>{row.commit.slice(0, 8)}</code></td>
                <td className="replay-file-cell" title={row.file}>
                  {row.file}
                </td>
                <td>
                  <span className={`replay-status status-${row.status.toLowerCase()}`}>
                    {row.status}
                  </span>
                </td>
                <td>
                  <span className={`replay-status status-${row.git_auto_status.toLowerCase()}`}>
                    {row.git_auto_status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="replay-footnote">
        Showing the first 30 records. Summary statistics include all
        {` ${replay.total_files} `}file comparisons.
      </p>
    </>
  ) : null}
</section>


          <footer>
            GitGraph <span>·</span> A Git-compatible merge analysis engine
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App
