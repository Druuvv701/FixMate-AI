
import { useEffect, useRef, useState } from 'react'

import {
  HardDrive,
  Search,
  FolderOpen,
  AlertTriangle,
  ShieldCheck
} from 'lucide-react'


interface StorageData {

  disk: {
    total_gb: number
    used_gb: number
    free_gb: number
    usage_percent: number
  }

  files_scanned: number

  skipped_entries: number

  scan_complete: boolean

  stop_reason: string | null

  scan_duration_seconds: number

  total_scanned_gb: number

  categories: {
    category: string
    size_bytes: number
    size_gb: number
  }[]

  folders: {
    folder: string
    size_bytes: number
    size_gb: number
  }[]

  largest_files: {
    name: string
    relative_path: string
    category: string
    size_bytes: number
    size_mb: number
  }[]

  scanned_folders: string[]

  unavailable_folders: string[]

  recommendation: string

}


function formatSize(bytes: number) {

  if (bytes >= 1024 ** 3) {

    return `${(bytes / 1024 ** 3).toFixed(2)} GiB`

  }

  if (bytes >= 1024 ** 2) {

    return `${(bytes / 1024 ** 2).toFixed(2)} MiB`

  }

  if (bytes >= 1024) {

    return `${(bytes / 1024).toFixed(2)} KiB`

  }

  return `${bytes} B`

}


export default function StorageAnalyzer() {

  const [data, setData] =
    useState<StorageData | null>(null)

  const [loading, setLoading] =
    useState(false)

  const [error, setError] = useState('')

  const [search, setSearch] = useState('')

  const [category, setCategory] = useState('ALL')


  const requestRef =
    useRef<AbortController | null>(null)


  useEffect(() => {

    return () => {
      requestRef.current?.abort()
    }

  }, [])


  async function analyzeStorage() {

    if (requestRef.current) return


    const controller = new AbortController()

    requestRef.current = controller


    setLoading(true)

    setError('')

    setData(null)


    const timeout = setTimeout(() => {

      controller.abort()

    }, 35000)


    try {

      const response = await fetch(

        'http://127.0.0.1:8000/api/storage-analysis',

        {
          signal: controller.signal
        }

      )


      if (!response.ok) {

        throw new Error('Storage analysis failed')

      }


      const result = await response.json()

      setData(result)


    } catch {

      setError(

        'Unable to complete storage analysis. Check the backend and try again.'

      )

    } finally {

      clearTimeout(timeout)

      requestRef.current = null

      setLoading(false)

    }

  }


  const filteredFiles = (

    data?.largest_files ?? []

  ).filter(file => {


    const query = search.toLowerCase()


    const matchesSearch =

      file.name.toLowerCase().includes(query)

      || file.relative_path.toLowerCase().includes(query)


    const matchesCategory =

      category === 'ALL'

      || file.category === category


    return matchesSearch && matchesCategory

  })


  const totalBytes =

    data?.categories.reduce(

      (total, item) => total + item.size_bytes,

      0

    ) ?? 0


  const largestFolderSize = Math.max(

    1,

    ...(data?.folders.map(

      item => item.size_bytes

    ) ?? [])

  )


  function getStorageStatus(usage: number) {

    if (usage >= 95) return 'Critical'

    if (usage >= 85) return 'Warning'

    return 'Normal'

  }


  return (

    <section

      className="panel storage-section"

      id="storage-analyzer"

    >


      <div className="event-header">

        <div>

          <h2>

            <HardDrive size={21} />

            Storage analyzer

          </h2>

          <p className="muted small">

            Identify large files and understand
            personal storage usage.

          </p>

        </div>


        <button

          onClick={analyzeStorage}

          disabled={loading}

        >

          <Search size={17} />

          {loading

            ? 'Analyzing...'

            : 'Analyze storage'

          }

        </button>

      </div>


      {loading && (

        <div className="storage-empty">

          <Search size={30} />

          <h3>Analyzing your files</h3>

          <p>Scanning standard personal folders...</p>

        </div>

      )}


      {error && (

        <div className="error-banner" role="alert">

          <AlertTriangle size={19} />

          {error}

        </div>

      )}


      {!data && !loading && !error && (

        <div className="storage-empty">

          <HardDrive size={38} />

          <h3>Run a storage analysis</h3>

          <p>

            Review large files, folder sizes
            and storage categories.

          </p>

          <button onClick={analyzeStorage}>

            Analyze storage

          </button>

        </div>

      )}


      {data && (

        <>


          {/* DRIVE SUMMARY */}

          <div className="storage-summary">

            <div className="storage-summary-heading">

              <div>

                <span className="muted small">

                  System drive utilization

                </span>

                <h3>

                  {data.disk.usage_percent}%

                </h3>

              </div>


              <span

                className={`severity ${
                  getStorageStatus(
                    data.disk.usage_percent
                  ).toLowerCase()
                }`}

              >

                {getStorageStatus(
                  data.disk.usage_percent
                )}

              </span>

            </div>


            <div className="storage-track">

              <div

                className="storage-used"

                style={{

                  width:
                    `${data.disk.usage_percent}%`,

                  background:

                    data.disk.usage_percent >= 95

                      ? '#ef4444'

                      : data.disk.usage_percent >= 85

                        ? '#f59e0b'

                        : '#3b82f6'

                }}

              />

            </div>


            <div className="storage-capacity-label">

              <span>

                {data.disk.used_gb} GiB used

              </span>

              <span>

                {data.disk.free_gb} GiB free

              </span>

            </div>

          </div>


          {/* STORAGE METRICS */}

          <div className="event-stats">

            <div className="event-stat">

              <span>Total capacity</span>

              <strong>

                {data.disk.total_gb} GiB

              </strong>

            </div>


            <div className="event-stat">

              <span>Available space</span>

              <strong>

                {data.disk.free_gb} GiB

              </strong>

            </div>


            <div className="event-stat">

              <span>Files scanned</span>

              <strong>

                {data.files_scanned.toLocaleString()}

              </strong>

            </div>


            <div className="event-stat">

              <span>Scanned file sizes</span>

              <strong>

                {data.total_scanned_gb} GiB

              </strong>

            </div>

          </div>


          {/* CATEGORY AND FOLDER ANALYSIS */}

          <div className="storage-breakdown">


            <div className="storage-subpanel">

              <h3>Storage by category</h3>


              {data.categories.map(item => (

                <div

                  className="storage-breakdown-row"

                  key={item.category}

                >

                  <div className="capacity-label">

                    <span>{item.category}</span>

                    <strong>

                      {formatSize(item.size_bytes)}

                    </strong>

                  </div>


                  <div className="capacity-track">

                    <div

                      className="storage-category-fill"

                      style={{

                        width:

                          `${
                            item.size_bytes /
                            Math.max(1, totalBytes) * 100
                          }%`

                      }}

                    />

                  </div>

                </div>

              ))}

            </div>


            <div className="storage-subpanel">

              <h3>Personal folder analysis</h3>


              {data.folders.map(item => (

                <div

                  className="storage-breakdown-row"

                  key={item.folder}

                >

                  <div className="capacity-label">

                    <span className="folder-label">

                      <FolderOpen size={16} />

                      {item.folder}

                    </span>

                    <strong>

                      {formatSize(item.size_bytes)}

                    </strong>

                  </div>


                  <div className="capacity-track">

                    <div

                      className="storage-folder-fill"

                      style={{

                        width:

                          `${
                            item.size_bytes /
                            largestFolderSize * 100
                          }%`

                      }}

                    />

                  </div>

                </div>

              ))}

            </div>

          </div>


          {/* LARGE FILES TABLE */}

          <div className="storage-subpanel">

            <h3>Largest files</h3>

            <p className="muted small">

              Up to 20 largest files
              identified in the scanned folders.

            </p>


            <div className="event-toolbar storage-toolbar">

              <div className="event-search">

                <Search size={17} />

                <input

                  aria-label="Search large files"

                  placeholder="Search files..."

                  value={search}

                  onChange={event =>

                    setSearch(event.target.value)

                  }

                />

              </div>


              <select

                aria-label="Filter file category"

                value={category}

                onChange={event =>

                  setCategory(event.target.value)

                }

              >

                <option value="ALL">

                  All categories

                </option>


                {data.categories.map(item => (

                  <option

                    value={item.category}

                    key={item.category}

                  >

                    {item.category}

                  </option>

                ))}

              </select>

            </div>


            <div className="event-table-container">

              <table className="event-table storage-table">

                <thead>

                  <tr>

                    <th>File name</th>

                    <th>Category</th>

                    <th>Size</th>

                  </tr>

                </thead>


                <tbody>

                  {filteredFiles.map(file => (

                    <tr key={file.relative_path}>


                      <td>

                        <strong>

                          {file.name}

                        </strong>


                        <div className="storage-path">

                          {file.relative_path}

                        </div>

                      </td>


                      <td>{file.category}</td>


                      <td>

                        {formatSize(file.size_bytes)}

                      </td>

                    </tr>

                  ))}

                </tbody>

              </table>


              {filteredFiles.length === 0 && (

                <div className="event-empty">

                  No matching files found.

                </div>

              )}

            </div>

          </div>


          {/* SCAN INFORMATION */}

          <div className="device-details">

            <span>Scan duration</span>

            <strong>

              {data.scan_duration_seconds} seconds

            </strong>


            <span>Scanned folders</span>

            <strong>

              {data.scanned_folders.join(', ') || 'None'}

            </strong>


            <span>Unavailable folders</span>

            <strong>

              {data.unavailable_folders.join(', ') || 'None'}

            </strong>


            <span>Skipped entries</span>

            <strong>{data.skipped_entries}</strong>


            <span>Scan status</span>

            <strong>

              {data.scan_complete

                ? 'Completed within scan limits'

                : `Partial scan: ${data.stop_reason}`

              }

            </strong>

          </div>


          <div className="battery-notice">

            <ShieldCheck size={19} />

            <p>

              {data.recommendation}

              {' '}

              Results cover selected personal folders,
              not the entire system drive.
              Reported sizes are logical file sizes.

            </p>

          </div>

        </>

      )}

    </section>

  )

}
