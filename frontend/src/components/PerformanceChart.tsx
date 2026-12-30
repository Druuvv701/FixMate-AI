import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from 'recharts'

interface Reading {
  time: string
  cpu: number
  ram: number
}

export default function PerformanceChart({ history }: { history: Reading[] }) {
  return (
    <section className="panel">
      <h2>Live resource utilization</h2>
      <p className="muted small">
        CPU and memory readings from
        the current monitoring session.
      </p>
      <div className="chart">
        <ResponsiveContainer
          width="100%"
          height={300}
        >
          <LineChart data={history}>
            <CartesianGrid
              stroke="#293241"
              strokeDasharray="3 3"
            />
            <XAxis
              dataKey="time"
              stroke="#94a3b8"
              fontSize={11}
              minTickGap={35}
            />
            <YAxis
              domain={[0, 100]}
              unit="%"
              stroke="#94a3b8"
              fontSize={11}
            />
            <Tooltip
              contentStyle={{
                background: '#18212e',
                border: '1px solid #344052',
                borderRadius: '5px'
              }}
              labelStyle={{
                color: '#e2e8f0'
              }}
            />
            <Line
              type="linear"
              dataKey="cpu"
              name="CPU"
              stroke="#60a5fa"
              strokeWidth={2}
              dot={false}
              isAnimationActive={false}
            />
            <Line
              type="linear"
              dataKey="ram"
              name="Memory"
              stroke="#2dd4bf"
              strokeWidth={2}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="chart-legend">
        <span>
          <i className="cpu-color" />
          CPU
        </span>
        <span>
          <i className="ram-color" />
          Memory
        </span>
      </div>
    </section>
  )
}
