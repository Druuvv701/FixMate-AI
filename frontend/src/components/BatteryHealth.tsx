
import { useEffect, useState } from 'react'

import {
  Battery,
  BatteryCharging,
  RefreshCw,
  AlertTriangle,
  Zap
} from 'lucide-react'


interface BatteryData {

  available: boolean
  charge_percentage: number | null
  power_plugged: boolean | null

  battery_name: string | null
  manufacturer: string | null
  chemistry: string | null

  design_capacity_mwh: number | null
  full_charge_capacity_mwh: number | null
  capacity_lost_mwh: number | null

  health_percentage: number | null
  degradation_percentage: number | null

  cycle_count: number | null
  battery_count: number

  timestamp: string
  status: string

}


function BatteryHealth() {

  const [data, setData] =
    useState<BatteryData | null>(null)

  const [loading, setLoading] = useState(true)

  const [error, setError] = useState('')

  const [refresh, setRefresh] = useState(0)


  useEffect(() => {

    let active = true

    const controller = new AbortController()

    setLoading(true)
    setError('')
    setData(null)

    const timeout = setTimeout(() => {
      controller.abort()
    }, 35000)


    async function fetchBatteryHealth() {

      try {

        const response = await fetch(
          'http://127.0.0.1:8000/api/battery-health',
          {
            signal: controller.signal
          }
        )

        if (!response.ok) {
          throw new Error('Battery API unavailable')
        }

        const result = await response.json()

        if (active) {
          setData(result)
        }

      } catch {

        if (active) {

          setError(
            'Unable to retrieve battery health information. Check the backend connection.'
          )

        }

      } finally {

        clearTimeout(timeout)

        if (active) {
          setLoading(false)
        }

      }

    }


    fetchBatteryHealth()


    return () => {

      active = false

      controller.abort()

      clearTimeout(timeout)

    }

  }, [refresh])


  function formatNumber(value: number | null) {

    return value === null
      ? 'Unavailable'
      : value.toLocaleString()

  }


  function formatCapacity(value: number | null) {

    return value === null
      ? 'Unavailable'
      : `${value.toLocaleString()} mWh`

  }


  function formatPercent(value: number | null) {

    return value === null
      ? 'Unavailable'
      : `${value}%`

  }


  const maxCapacity = Math.max(
    1,
    data?.design_capacity_mwh ?? 0,
    data?.full_charge_capacity_mwh ?? 0
  )


  return (

    <section
      className="panel battery-section"
      id="battery-health"
    >

      <div className="event-header">

        <div>

          <h2>
            <Battery size={21} />
            Battery health
          </h2>

          <p className="muted small">
            Capacity and degradation analysis
            from Windows battery reports.
          </p>

        </div>

        <button
          disabled={loading}
          onClick={() => setRefresh(
            previous => previous + 1
          )}
        >

          <RefreshCw size={16} />

          {loading
            ? 'Analyzing...'
            : 'Refresh battery report'
          }

        </button>

      </div>


      {loading && (

        <p className="muted">
          Generating Windows battery report...
        </p>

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


      {data && !data.available && (

        <p className="muted">
          No battery detected on this device.
        </p>

      )}


      {data && data.available && (

        <>

          <div className="battery-overview">

            <div className="battery-hero">

              <span className="muted">
                Estimated battery health
              </span>

              <div className="battery-health-value">

                {formatPercent(
                  data.health_percentage
                )}

              </div>

              <p className="muted small">
                Full charge capacity relative
                to original design capacity.
              </p>


              {data.health_percentage !== null && (

                <div className="battery-meter">

                  <div

                    className="battery-meter-fill"

                    style={{

                      width:
                        `${Math.min(
                          100,
                          Math.max(
                            0,
                            data.health_percentage
                          )
                        )}%`

                    }}

                  />

                </div>

              )}

            </div>


            <div className="battery-charge-card">

              <div className="metric-heading">

                {data.power_plugged
                  ? <BatteryCharging size={21} />
                  : <Battery size={21} />
                }

                Current charge

              </div>

              <strong>
                {formatPercent(
                  data.charge_percentage
                )}
              </strong>

              <span className="muted small">

                {data.power_plugged === null
                  ? 'Power status unavailable'
                  : data.power_plugged
                    ? 'Connected to power'
                    : 'Running on battery'
                }

              </span>

            </div>

          </div>


          <div className="event-stats">

            <div className="event-stat">

              <span>Design capacity</span>

              <strong className="battery-stat-value">

                {formatCapacity(
                  data.design_capacity_mwh
                )}

              </strong>

            </div>


            <div className="event-stat">

              <span>Full charge capacity</span>

              <strong className="battery-stat-value">

                {formatCapacity(
                  data.full_charge_capacity_mwh
                )}

              </strong>

            </div>


            <div className="event-stat">

              <span>Capacity degradation</span>

              <strong
                className="battery-stat-value event-warning"
              >

                {formatPercent(
                  data.degradation_percentage
                )}

              </strong>

            </div>


            <div className="event-stat">

              <span>Charge cycles</span>

              <strong className="battery-stat-value">

                {formatNumber(data.cycle_count)}

              </strong>

            </div>

          </div>


          <div className="battery-comparison">

            <h3>Battery capacity comparison</h3>


            <div className="capacity-row">

              <div className="capacity-label">

                <span>Original design capacity</span>

                <strong>

                  {formatCapacity(
                    data.design_capacity_mwh
                  )}

                </strong>

              </div>

              <div className="capacity-track">

                <div

                  className="capacity-original"

                  style={{

                    width:
                      `${
                        (data.design_capacity_mwh ?? 0)
                        / maxCapacity * 100
                      }%`

                  }}

                />

              </div>

            </div>


            <div className="capacity-row">

              <div className="capacity-label">

                <span>Current full charge capacity</span>

                <strong>

                  {formatCapacity(
                    data.full_charge_capacity_mwh
                  )}

                </strong>

              </div>

              <div className="capacity-track">

                <div

                  className="capacity-current"

                  style={{

                    width:
                      `${
                        (data.full_charge_capacity_mwh ?? 0)
                        / maxCapacity * 100
                      }%`

                  }}

                />

              </div>

            </div>


            <p className="muted small">

              Capacity lost:
              {' '}
              {formatCapacity(
                data.capacity_lost_mwh
              )}

            </p>

          </div>


          <div className="battery-device-details">

            <h3>
              <Zap size={18} />
              Battery information
            </h3>

            <div className="device-details">

              <span>Battery name</span>
              <strong>
                {data.battery_name ?? 'Unavailable'}
              </strong>

              <span>Manufacturer</span>
              <strong>
                {data.manufacturer ?? 'Unavailable'}
              </strong>

              <span>Chemistry</span>
              <strong>
                {data.chemistry ?? 'Unavailable'}
              </strong>

              <span>Installed batteries</span>
              <strong>{data.battery_count}</strong>

              <span>Report status</span>
              <strong>{data.status}</strong>

              <span>Last battery report</span>
              <strong>
                {new Date(
                  data.timestamp
                ).toLocaleString()}
              </strong>

            </div>

          </div>


          <div className="battery-notice">

            <AlertTriangle size={18} />

            <p>

              Battery health is an estimate based
              on reported capacity measurements.
              It does not predict the exact
              remaining lifespan of your battery.

            </p>

          </div>

        </>

      )}

    </section>

  )

}


export default BatteryHealth
