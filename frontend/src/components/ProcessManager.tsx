
import { useEffect, useRef, useState } from 'react'

import {

  Cpu,

  MemoryStick,

  Search,

  RefreshCw,

  AlertTriangle

} from 'lucide-react'


interface ProcessInfo {

  pid: number

  name: string

  cpu_usage: number | null

  memory_mb: number | null

  status: string

}


interface ProcessData {

  timestamp: string

  total_processes: number

  sampled_processes: number

  skipped_processes: number

  logical_cpu_cores: number

  top_cpu_processes: ProcessInfo[]

  top_memory_processes: ProcessInfo[]

  processes: ProcessInfo[]

  recommendation: string

}


type SortMode = 'CPU' | 'MEMORY' | 'NAME'


export default function ProcessManager() {


  const [data, setData] =

    useState<ProcessData | null>(null)


  const [loading, setLoading] =

    useState(false)


  const [error, setError] =

    useState('')


  const [search, setSearch] =

    useState('')


  const [sortBy, setSortBy] =

    useState<SortMode>('CPU')


  const requestRef =

    useRef<AbortController | null>(null)


  useEffect(() => {

    return () => {

      requestRef.current?.abort()

    }

  }, [])


  // FETCH PROCESS INFORMATION

  async function fetchProcesses() {


    if (requestRef.current) return


    const controller = new AbortController()

    requestRef.current = controller


    setLoading(true)

    setError('')

    setData(null)


    const timeout = setTimeout(() => {

      controller.abort()

    }, 20000)


    try {


      const response = await fetch(

        'http://127.0.0.1:8000/api/processes',

        {

          signal: controller.signal

        }

      )


      if (!response.ok) {

        throw new Error('Process API unavailable')

      }


      const result: ProcessData =

        await response.json()


      setData(result)


    } catch {


      setError(

        'Unable to retrieve process information. Check the backend connection.'

      )


    } finally {


      clearTimeout(timeout)

      requestRef.current = null

      setLoading(false)


    }

  }


  // FILTER PROCESSES

  const filteredProcesses =

    (data?.processes ?? [])

      .filter(process => {


        const query =

          search.toLowerCase().trim()


        return (

          process.pid !== 0 &&

          (

            process.name.toLowerCase().includes(query)

            || String(process.pid).includes(query)

          )

        )


      })

      .sort((a, b) => {


        if (sortBy === 'MEMORY') {

          return (

            (b.memory_mb ?? -1)

            - (a.memory_mb ?? -1)

          )

        }


        if (sortBy === 'NAME') {

          return a.name.localeCompare(b.name)

        }


        return (

          (b.cpu_usage ?? -1)

          - (a.cpu_usage ?? -1)

        )


      })


  // FORMAT RESOURCE USAGE

  function formatCPU(value: number | null) {


    return value === null

      ? 'Unavailable'

      : `${value.toFixed(2)}%`


  }


  function formatMemory(value: number | null) {


    if (value === null) {

      return 'Unavailable'

    }


    if (value >= 1024) {

      return `${(value / 1024).toFixed(2)} GiB`

    }


    return `${value.toFixed(1)} MiB`


  }


  const topCPU =

    [...(data?.processes ?? [])]

      .filter(item =>

        item.pid !== 0 &&

        item.cpu_usage !== null

      )

      .sort((a, b) =>

        (b.cpu_usage ?? 0)

        - (a.cpu_usage ?? 0)

      )

      .slice(0, 5)


  const topMemory =

    (data?.top_memory_processes ?? [])

      .filter(item => item.pid !== 0)

      .slice(0, 5)


  const maxMemory = Math.max(

    1,

    ...topMemory.map(

      item => item.memory_mb ?? 0

    )

  )


  return (


    <section

      className="panel process-section"

      id="process-manager"

    >


      <div className="event-header">


        <div>


          <h2>

            <Cpu size={21} />

            Process manager

          </h2>


          <p className="muted small">

            Inspect running processes and
            resource consumption.

          </p>


        </div>


        <button

          disabled={loading}

          onClick={fetchProcesses}

        >


          <RefreshCw size={17} />


          {loading

            ? 'Scanning...'

            : 'Refresh processes'

          }


        </button>


      </div>


      {loading && (


        <div className="storage-empty">


          <Cpu size={32} />


          <h3>Scanning running processes</h3>


          <p>

            Measuring CPU and memory utilization...

          </p>


        </div>


      )}


      {error && (


        <div

          className="error-banner"

          role="alert"

        >


          <AlertTriangle size={19} />


          {error}


        </div>


      )}


      {!data && !loading && !error && (


        <div className="storage-empty">


          <Cpu size={38} />


          <h3>Inspect running processes</h3>


          <p>

            Identify applications using
            CPU and memory resources.

          </p>


          <button onClick={fetchProcesses}>

            Scan processes

          </button>


        </div>


      )}


      {data && (


        <>


          {/* PROCESS OVERVIEW */}


          <div className="event-stats">


            <div className="event-stat">


              <span>Running processes</span>


              <strong>

                {data.total_processes}

              </strong>


            </div>


            <div className="event-stat">


              <span>Sampled processes</span>


              <strong>

                {data.sampled_processes}

              </strong>


            </div>


            <div className="event-stat">


              <span>Skipped processes</span>


              <strong>

                {data.skipped_processes}

              </strong>


            </div>


            <div className="event-stat">


              <span>Logical CPU cores</span>


              <strong>

                {data.logical_cpu_cores}

              </strong>


            </div>


          </div>


          {/* TOP RESOURCE CONSUMERS */}


          <div className="storage-breakdown">


            <div className="storage-subpanel">


              <h3 className="process-panel-heading">

                <Cpu size={18} />

                Top CPU consumers

              </h3>


              {topCPU.map(process => (


                <div

                  className="storage-breakdown-row"

                  key={process.pid}

                >


                  <div className="capacity-label">


                    <span>

                      {process.name}

                    </span>


                    <strong>

                      {formatCPU(process.cpu_usage)}

                    </strong>


                  </div>


                  <div className="capacity-track">


                    <div

                      className="process-cpu-fill"

                      style={{

                        width:

                          `${Math.min(

                            100,

                            Math.max(

                              0,

                              process.cpu_usage ?? 0

                            )

                          )}%`

                      }}

                    />


                  </div>


                </div>


              ))}


            </div>


            <div className="storage-subpanel">


              <h3 className="process-panel-heading">

                <MemoryStick size={18} />

                Top memory consumers

              </h3>


              {topMemory.map(process => (


                <div

                  className="storage-breakdown-row"

                  key={process.pid}

                >


                  <div className="capacity-label">


                    <span>

                      {process.name}

                    </span>


                    <strong>

                      {formatMemory(process.memory_mb)}

                    </strong>


                  </div>


                  <div className="capacity-track">


                    <div

                      className="process-memory-fill"

                      style={{

                        width:

                          `${

                            (process.memory_mb ?? 0)

                            / maxMemory * 100

                          }%`

                      }}

                    />


                  </div>


                </div>


              ))}


            </div>


          </div>


          {/* PROCESS LIST */}


          <div className="storage-subpanel">


            <h3>Running processes</h3>


            <div className="event-toolbar storage-toolbar">


              <div className="event-search">


                <Search size={17} />


                <input

                  aria-label="Search processes"

                  placeholder="Search process name or PID"

                  value={search}

                  onChange={event =>

                    setSearch(event.target.value)

                  }

                />


              </div>


              <select

                aria-label="Sort processes"

                value={sortBy}

                onChange={event =>

                  setSortBy(

                    event.target.value as SortMode

                  )

                }

              >


                <option value="CPU">

                  Highest CPU usage

                </option>


                <option value="MEMORY">

                  Highest memory usage

                </option>


                <option value="NAME">

                  Process name

                </option>


              </select>


            </div>


            <div className="event-table-container process-table-container">


              <table className="event-table process-table">


                <thead>


                  <tr>

                    <th>Process name</th>

                    <th>PID</th>

                    <th>CPU usage</th>

                    <th>Memory usage</th>

                    <th>Status</th>

                  </tr>


                </thead>


                <tbody>


                  {filteredProcesses.map(process => (


                    <tr key={process.pid}>


                      <td>{process.name}</td>


                      <td>{process.pid}</td>


                      <td>

                        {formatCPU(process.cpu_usage)}

                      </td>


                      <td>

                        {formatMemory(process.memory_mb)}

                      </td>


                      <td>

                        {process.status}

                      </td>


                    </tr>


                  ))}


                </tbody>


              </table>


              {filteredProcesses.length === 0 && (


                <div className="event-empty">


                  No matching processes found.


                </div>


              )}


            </div>


            <div className="event-footer">


              Showing {filteredProcesses.length} processes.

              {' '}

              System Idle Process excluded.


            </div>


          </div>


          <div className="event-footer">


            Last scan:

            {' '}

            {new Date(data.timestamp).toLocaleString()}


          </div>


          <div className="battery-notice">


            <AlertTriangle size={18} />


            <p>


              {data.recommendation}

              {' '}

              CPU readings are normalized across logical
              cores. Memory values can include shared pages.


            </p>


          </div>


        </>


      )}


    </section>


  )


}
