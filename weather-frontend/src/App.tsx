
import { useState } from 'react'
import RouteMap from './RouteMap'
import './App.css'
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

interface RiskBreakdown {
  Low: number
  Moderate: number
  High: number
  Severe: number
  'No Travel': number
}

interface RouteSummary {
  route_id: number
  miles_by_risk: RiskBreakdown
  average_risk_score: number
  total_miles: number
  duration_hours: number
  has_no_travel: boolean
}

interface HourlyForecast {
  forecast_time: string
  weather: {
    temperature_c: number
    wind_speed_mph: number
    precipitation_inches: number
    rain_inches: number
    snowfall_cm: number
  }
  risk: {
    wind_risk: string
    rain_risk: string
    snow_risk: string
    overall_risk: string
  }
}

interface Checkpoint {
  checkpoint_number: number
  distance_miles: number
  latitude: number
  longitude: number
  estimated_arrival: string
  weather: {
    forecast_time: string
    temperature_c: number
    wind_speed_mph: number
    precipitation_inches: number
    rain_inches: number
    snowfall_cm: number
  }
  risk: {
    wind_risk: string
    rain_risk: string
    snow_risk: string
    overall_risk: string
  }
  hourly_forecast: HourlyForecast[]
}

interface RouteDetail {
  route_id: number
  distance_km: number
  duration_hours: number
  coordinates: {
    latitude: number
    longitude: number
  }[]
  checkpoints: Checkpoint[]
}

interface RouteResponse {
  status: string
  message: string
  data?: {
    origin: string
    destination: string
    departure: string
    loadWeight: number
    routes: RouteSummary[]
    recommended_route_id: number | null
    route_details: RouteDetail[]
  }
}

function App() {
  const [origin, setOrigin] = useState('')
  const [destination, setDestination] = useState('')
  const [departure, setDeparture] = useState('')
  const [loadWeight, setLoadWeight] = useState('')

  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const [routes, setRoutes] = useState<RouteSummary[]>([])
  const [routeDetails, setRouteDetails] = useState<RouteDetail[]>([])
  const [recommendedRouteId, setRecommendedRouteId] =
    useState<number | null>(null)

  const [selectedHour, setSelectedHour] = useState(0)

  // Generate routes using the Django backend.
  const handleSubmit = async (
    event: React.FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault()

    if (origin.trim().toLowerCase() === destination.trim().toLowerCase()) {
      setError('Origin and destination cannot be the same.')
      return
    }

    setLoading(true)
    setMessage('')
    setError('')
    setRoutes([])
    setRouteDetails([])
    setRecommendedRouteId(null)
    setSelectedHour(0)

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/routes/`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            origin: origin.trim(),
            destination: destination.trim(),
            departure,
            loadWeight,
          }),
        }
      )

      const responseText = await response.text()

      let data: RouteResponse | null = null

      try {
        data = JSON.parse(responseText) as RouteResponse
      } catch {
        throw new Error(
          `Server returned an unexpected response (${response.status}). Check the Django terminal.`
        )
      }

      if (!response.ok) {
        throw new Error(
          data?.message || `Request failed (${response.status}).`
        )
      }

      if (!data?.data) {
        throw new Error('The server did not return route information.')
      }

      setMessage(data.message)
      setRoutes(data.data.routes || [])
      setRouteDetails(data.data.route_details || [])
      setRecommendedRouteId(
        data.data.recommended_route_id ?? null
      )

      console.log('Backend response:', data)

    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Request failed.'
      )
    } finally {
      setLoading(false)
    }
  }

  // Calculate the time selected by the forecast slider.
  const selectedForecastTimestamp = departure
    ? new Date(departure).getTime() +
      selectedHour * 60 * 60 * 1000
    : NaN

  const selectedForecastTime = Number.isFinite(
    selectedForecastTimestamp
  )
    ? new Date(selectedForecastTimestamp).toLocaleString('en-IN')
    : ''

  // Check whether forecast information exists for the selected hour.
  const allCheckpoints = routeDetails.flatMap(
    (route) => route.checkpoints
  )

  const availableCheckpoints = allCheckpoints.filter(
    (checkpoint) => {
      if (!checkpoint.hourly_forecast?.length) {
        return false
      }

      return checkpoint.hourly_forecast.some((forecast) => {
        const forecastTimestamp = new Date(
          forecast.forecast_time
        ).getTime()

        const difference = Math.abs(
          forecastTimestamp - selectedForecastTimestamp
        )

        return (
          Number.isFinite(forecastTimestamp) &&
          difference <= 60 * 60 * 1000
        )
      })
    }
  )

  const totalCheckpoints = allCheckpoints.length
  const availableCount = availableCheckpoints.length

  const forecastUnavailable =
    routes.length > 0 && availableCount === 0

  const forecastPartial =
    availableCount > 0 &&
    availableCount < totalCheckpoints

  return (
    <div className="app">

      
<header className="app-header">
  <div className="header-content">
    <div className="brand-tag">SMART LOGISTICS • WEATHER INTELLIGENCE</div>
    <h1>Weather<span>Truck</span> Routing</h1>
    <p>
      Smarter routes. Safer journeys. Weather-aware decisions.
    </p>
  </div>

  <div className="road-animation" aria-hidden="true">
    <div className="road-line" />
    <div className="moving-truck">🚛</div>
    <div className="road-glow" />
  </div>
</header>


      <form onSubmit={handleSubmit}>

        <label>Starting Location</label>
        <input
          type="text"
          placeholder="Enter origin"
          value={origin}
          onChange={(event) => setOrigin(event.target.value)}
          required
        />

        <label>Destination</label>
        <input
          type="text"
          placeholder="Enter destination"
          value={destination}
          onChange={(event) => setDestination(event.target.value)}
          required
        />

        <label>Departure Date and Time</label>
        <input
          type="datetime-local"
          value={departure}
          onChange={(event) => setDeparture(event.target.value)}
          required
        />

        <label>Truck Load Weight (lbs)</label>
        <input
          type="number"
          placeholder="Enter load weight"
          min="0.01"
          step="any"
          value={loadWeight}
          onChange={(event) => setLoadWeight(event.target.value)}
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? 'Generating Routes...' : 'Generate Routes'}
        </button>

      </form>

      {message && (
        <p className="success">{message}</p>
      )}

      {error && (
        <p className="error">{error}</p>
      )}

      {routes.length > 0 && (
        <div className="routes-container">

<div className="summary-grid">
  <div className="summary-card">
    <span className="summary-icon">🛣️</span>
    <p>Routes Generated</p>
    <h3>{routes.length}</h3>
  </div>

  <div className="summary-card">
    <span className="summary-icon">⭐</span>
    <p>Recommended Route</p>
    <h3>
      {recommendedRouteId !== null
        ? `Route ${recommendedRouteId}`
        : 'Unavailable'}
    </h3>
  </div>

  <div className="summary-card">
    <span className="summary-icon">📍</span>
    <p>Total Checkpoints</p>
    <h3>
      {routeDetails.reduce(
        (total, route) => total + route.checkpoints.length,
        0
      )}
    </h3>
  </div>

  <div className="summary-card">
    <span className="summary-icon">⏱️</span>
    <p>Shortest Travel Time</p>
    <h3>
      {Math.min(...routes.map(route => route.duration_hours)).toFixed(1)} hrs
    </h3>
  </div>
</div>


          <h2>Route Analysis</h2>

          <section className="forecast-section">

            <h2>Weather Risk Heatmap</h2>

            <div className="forecast-slider">

              <label>
                Forecast Hour: {selectedHour} / 48
              </label>

              <input
                type="range"
                min="0"
                max="48"
                step="1"
                value={selectedHour}
                onChange={(event) =>
                  setSelectedHour(Number(event.target.value))
                }
              />

              <p>
                Selected Forecast Time: {selectedForecastTime}
              </p>

              {forecastUnavailable && (
                <p className="forecast-warning">
                  Weather forecast unavailable for this time.
                  The selected hour is outside the available
                  weather forecast range.
                </p>
              )}

              {forecastPartial && (
                <p className="forecast-info">
                  Weather data available for {availableCount} of{' '}
                  {totalCheckpoints} checkpoints. Some locations
                  do not have forecast data for this time.
                </p>
              )}

              {!forecastUnavailable && !forecastPartial && (
                <p className="forecast-success">
                  Weather data available for all {totalCheckpoints}{' '}
                  checkpoints.
                </p>
              )}

            </div>

          </section>

          <h2>Route Map</h2>

          <RouteMap
            routes={routeDetails}
            recommendedRouteId={recommendedRouteId}
            selectedHour={selectedHour}
            departure={departure}
          />

          {recommendedRouteId !== null ? (
            <p className="success">
              Recommended Route: Route {recommendedRouteId}
            </p>
          ) : (
            <p className="error">
              No safe route available. All routes contain
              No Travel conditions.
            </p>
          )}

          <h2>Route Comparison</h2>

          {routes.map((route) => {
            const details = routeDetails.find(
              (item) => item.route_id === route.route_id
            )

            const isRecommended =
              route.route_id === recommendedRouteId

            return (
              <div
                className={`route-card ${
                  isRecommended ? 'recommended-route' : ''
                }`}
                key={route.route_id}
              >

                <h3>
                  Route {route.route_id}
                  {isRecommended && ' ⭐ Recommended'}
                </h3>

                <p>
                  <strong>Distance:</strong>{' '}
                  {route.total_miles.toFixed(2)} miles
                </p>

                <p>
                  <strong>Travel Duration:</strong>{' '}
                  {route.duration_hours.toFixed(2)} hours
                </p>

                <p>
                  <strong>Average Risk Score:</strong>{' '}
                  {route.average_risk_score}
                </p>

                <p>
                  <strong>Low Risk:</strong>{' '}
                  {route.miles_by_risk.Low.toFixed(2)} miles
                </p>

                <p>
                  <strong>Moderate Risk:</strong>{' '}
                  {route.miles_by_risk.Moderate.toFixed(2)} miles
                </p>

                <p>
                  <strong>High Risk:</strong>{' '}
                  {route.miles_by_risk.High.toFixed(2)} miles
                </p>

                <p>
                  <strong>Severe Risk:</strong>{' '}
                  {route.miles_by_risk.Severe.toFixed(2)} miles
                </p>

                <p>
                  <strong>No Travel:</strong>{' '}
                  {route.miles_by_risk['No Travel'].toFixed(2)} miles
                </p>

                <p>
                  <strong>Checkpoints:</strong>{' '}
                  {details?.checkpoints.length ?? 0}
                </p>

                <p>
                  <strong>Map Points:</strong>{' '}
                  {details?.coordinates.length ?? 0}
                </p>

              </div>
            )
          })}

        </div>
      )}

    </div>
  )
}

export default App
