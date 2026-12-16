type Commit = {
  id: string
  hash: string
  message: string
  author: string
  time: string
  parents: string[]
  type: string
}

type CommitGraphProps = {
  commits: Commit[]
}

const ROW_HEIGHT = 76
const LANE_WIDTH = 24
const NODE_SIZE = 12

type Position = {
  row: number
  lane: number
}

type Edge = {
  key: string
  fromLane: number
  fromRow: number
  toLane: number
  toRow: number
  isMerge: boolean
}

export default function CommitGraph({ commits }: CommitGraphProps) {
  // Each lane stores the next commit expected in that lane.
  const lanes: (string | null)[] = []
  const positions = new Map<string, Position>()
  const rowLanes: number[] = []
  let maxLaneCount = 1

  commits.forEach((commit, row) => {
    const hash = commit.hash || commit.id
    const parents = commit.parents ?? []

    // Find the lane waiting for this commit.
    let lane = lanes.indexOf(hash)

    // If this commit starts a new visible path, reuse an empty lane.
    if (lane === -1) {
      lane = lanes.indexOf(null)

      if (lane === -1) {
        lane = lanes.length
        lanes.push(null)
      }
    }

    rowLanes[row] = lane
    positions.set(hash, { row, lane })

    const firstParent = parents[0]

    // Continue the first-parent history in this lane.
    if (firstParent) {
      const existingLane = lanes.indexOf(firstParent)

      if (existingLane !== -1 && existingLane !== lane) {
        // The first parent already has a lane.
        // Join the lanes instead of drawing a duplicate branch.
        lanes[lane] = firstParent
        lanes[existingLane] = null
      } else {
        lanes[lane] = firstParent
      }
    } else {
      lanes[lane] = null
    }

    // Keep additional parents in their existing lanes,
    // or allocate a new lane when necessary.
    for (const parent of parents.slice(1)) {
      if (lanes.includes(parent)) continue

      let freeLane = lanes.indexOf(null)

      if (freeLane === -1) {
        freeLane = lanes.length
        lanes.push(null)
      }

      lanes[freeLane] = parent
    }

    maxLaneCount = Math.max(maxLaneCount, lanes.length)
  })

  const graphWidth = maxLaneCount * LANE_WIDTH + 12
  const graphHeight = commits.length * ROW_HEIGHT

  // Build edges after all visible commit positions are known.
  const edges: Edge[] = []

  commits.forEach((commit, row) => {
    const hash = commit.hash || commit.id
    const sourceLane = rowLanes[row]

    ;(commit.parents ?? []).forEach((parent, parentIndex) => {
      const target = positions.get(parent)

      // A parent outside the displayed commit range has no visible edge.
      if (!target) return

      edges.push({
        key: `${hash}-${parent}`,
        fromLane: sourceLane,
        fromRow: row,
        toLane: target.lane,
        toRow: target.row,
        isMerge: parentIndex > 0,
      })
    })
  })

  return (
    <div className="real-commit-graph">
      <svg
        className="commit-graph-lines"
        width={graphWidth}
        height={graphHeight}
        viewBox={`0 0 ${graphWidth} ${graphHeight}`}
        aria-hidden="true"
      >
        {edges.map((edge) => {
          const x1 = edge.fromLane * LANE_WIDTH + NODE_SIZE / 2
          const y1 = edge.fromRow * ROW_HEIGHT + ROW_HEIGHT / 2
          const x2 = edge.toLane * LANE_WIDTH + NODE_SIZE / 2
          const y2 = edge.toRow * ROW_HEIGHT + ROW_HEIGHT / 2
          const middleY = (y1 + y2) / 2

          const path = [
            `M ${x1} ${y1}`,
            `C ${x1} ${middleY}`,
            `${x2} ${middleY}`,
            `${x2} ${y2}`,
          ].join(' ')

          return (
            <path
              key={edge.key}
              d={path}
              fill="none"
              stroke={edge.isMerge ? '#a78bfa' : '#64748b'}
              strokeWidth="2"
              strokeLinecap="round"
              opacity="0.9"
            />
          )
        })}
      </svg>

      {commits.map((commit, index) => {
        const lane = rowLanes[index]
        const isMerge = (commit.parents ?? []).length > 1

        return (
          <div
            className="real-commit-row"
            key={commit.hash || commit.id}
          >
            <div
              className="real-commit-graph-space"
              style={{ width: graphWidth }}
            >
              <span
                className={`real-commit-node ${isMerge ? 'is-merge' : ''}`}
                style={{
                  left: lane * LANE_WIDTH,
                }}
              />
            </div>

            <div className="real-commit-details">
              <strong>{commit.message}</strong>

              <div className="real-commit-meta">
                <code>{commit.id}</code>
                <span>{commit.author}</span>
                <span>{commit.time}</span>
              </div>
            </div>

            {isMerge && <span className="merge-tag">MERGE</span>}
          </div>
        )
      })}
    </div>
  )
}
