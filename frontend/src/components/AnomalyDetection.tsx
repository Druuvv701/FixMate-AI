
import { useEffect, useState } from 'react'

import {
  BrainCircuit,
  RefreshCw,
  AlertTriangle,
  CheckCircle2
} from 'lucide-react'


interface ModelMetadata {

  algorithm: string
  features: string[]
  training_records: number
  testing_records: number
  total_records: number
  normal_predictions: number
  anomaly_predictions: number
  test_anomaly_rate: number
  rule_flagged_records: number
  contamination: number
  trained_at: string
  evaluation_type: string

}


interface ModelPrediction {

  model_available: true
  algorithm: string
  is_anomaly: boolean
  status: string
  decision_score: number
  recommendation: string
  timestamp: string

  current_metrics: {
    cpu_usage: number
    ram_usage: number
    process_count: number
  }

  model_metadata: ModelMetadata

}


interface ModelUnavailable {

  model_available: false
  status: string

}


type AnomalyData =
  ModelPrediction | ModelUnavailable


export default function AnomalyDetection() {

  const [data, setData] =
    useState<AnomalyData | null>(null)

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
    }, 15000)


    async function loadPrediction() {

      try {

        const response = await fetch(
          'http://127.0.0.1:8000/api/anomaly',
          {
            signal: controller.signal
          }
        )

        if (!response.ok) {
          throw new Error('Anomaly API unavailable')
        }

        const result = await response.json()

        if (active) {
          setData(result)
        }

      } catch {

        if (active) {

          setError(
            'Unable to retrieve anomaly prediction. Check the backend and trained model.'
          )

        }

      } finally {

        clearTimeout(timeout)

        if (active) {
          setLoading(false)
        }

      }

    }


    loadPrediction()


    return () => {

      active = false

      controller.abort()

      clearTimeout(timeout)

    }

  }, [refresh])


  return (

    <section
      className="panel anomaly-section"
      id="anomaly-detection"
    >

      <div className="event-header">

        <div>

          <h2>

            <BrainCircuit size={21} />

            ML anomaly detection

          </h2>

          <p className="muted small">

            Isolation Forest analysis of
            current system behavior.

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
            : 'Analyze system'
          }

        </button>

      </div>


      {loading && (

        <p className="muted">

          Running anomaly detection...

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


      {data && !data.model_available && (

        <div className="battery-notice">

          <AlertTriangle size={18} />

          <p>

            No trained model is available.
            Collect telemetry and train
            the Isolation Forest model first.

          </p>

        </div>

      )}


      {data && data.model_available && (

        <>

          <div className="prediction-card">

            <div

              className={
                data.is_anomaly
                  ? 'prediction-warning'
                  : 'prediction-normal'
              }

            >

              {data.is_anomaly

                ? <AlertTriangle size={30} />

                : <CheckCircle2 size={30} />

              }


              <div>

                <span className="muted small">

                  Current model prediction

                </span>

                <h3>{data.status}</h3>

              </div>

            </div>


            <p className="prediction-description">

              {data.recommendation}

            </p>


            <div className="prediction-score">

              <span>Model decision score</span>

              <strong>

                {data.decision_score.toFixed(6)}

              </strong>

            </div>


            <p className="muted small">

              Decision boundary: 0.
              Negative scores indicate
              unusual readings.

            </p>

          </div>


          <div className="event-stats">

            <div className="event-stat">

              <span>CPU usage</span>

              <strong>

                {data.current_metrics.cpu_usage}%

              </strong>

            </div>


            <div className="event-stat">

              <span>RAM usage</span>

              <strong>

                {data.current_metrics.ram_usage}%

              </strong>

            </div>


            <div className="event-stat">

              <span>Running processes</span>

              <strong>

                {data.current_metrics.process_count}

              </strong>

            </div>


            <div className="event-stat">

              <span>Dataset records</span>

              <strong>

                {data.model_metadata.total_records.toLocaleString()}

              </strong>

            </div>

          </div>


          <div className="anomaly-model-details">

            <h3>Model information</h3>

            <div className="device-details">

              <span>Algorithm</span>

              <strong>{data.algorithm}</strong>


              <span>Training records</span>

              <strong>

                {data.model_metadata.training_records}

              </strong>


              <span>Testing records</span>

              <strong>

                {data.model_metadata.testing_records}

              </strong>


              <span>Selected features</span>

              <strong>

                {data.model_metadata.features
                  .map(feature =>
                    feature.replaceAll('_', ' ')
                  ).join(', ')}

              </strong>


              <span>Contamination parameter</span>

              <strong>

                {data.model_metadata.contamination * 100}%

              </strong>


              <span>Last trained</span>

              <strong>

                {new Date(
                  data.model_metadata.trained_at
                ).toLocaleString()}

              </strong>


              <span>Last prediction</span>

              <strong>

                {new Date(
                  data.timestamp
                ).toLocaleString()}

              </strong>

            </div>

          </div>


          <div className="anomaly-evaluation">

            <h3>Held-out dataset evaluation</h3>


            <div className="evaluation-legend">

              <span>

                Typical:
                {' '}
                {data.model_metadata.normal_predictions}

              </span>

              <span>

                Unusual:
                {' '}
                {data.model_metadata.anomaly_predictions}

              </span>

            </div>


            <div className="anomaly-bar">

              <div

                className="normal-segment"

                style={{

                  width:
                    `${
                      data.model_metadata.normal_predictions
                      / Math.max(
                        1,
                        data.model_metadata.testing_records
                      ) * 100
                    }%`

                }}

              />

              <div

                className="anomaly-segment"

                style={{

                  width:
                    `${
                      data.model_metadata.anomaly_predictions
                      / Math.max(
                        1,
                        data.model_metadata.testing_records
                      ) * 100
                    }%`

                }}

              />

            </div>


            <div className="device-details">

              <span>Held-out anomaly rate</span>

              <strong>

                {data.model_metadata.test_anomaly_rate}%

              </strong>


              <span>Threshold rule flags</span>

              <strong>

                {data.model_metadata.rule_flagged_records}

              </strong>


              <span>Evaluation method</span>

              <strong>

                {data.model_metadata.evaluation_type}

              </strong>

            </div>


          </div>


          <div className="battery-notice">

            <AlertTriangle size={18} />

            <p>

              Experimental unsupervised model.
              Anomaly predictions are not confirmed
              faults. Accuracy is unavailable
              without verified labels.

            </p>

          </div>

        </>

      )}

    </section>

  )

}
