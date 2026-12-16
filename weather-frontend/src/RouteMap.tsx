
import {
  MapContainer,
  TileLayer,
  Polyline,
  Marker,
  Popup,
  Circle,
  useMap,
} from 'react-leaflet'

import L from 'leaflet'
import { useEffect } from 'react'

interface Coordinate {
  latitude: number
  longitude: number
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
    overall_risk: string
  }
}


interface Checkpoint {
  checkpoint_number: number
  distance_miles: number
  latitude: number
  longitude: number
  estimated_arrival: string
  risk: {
    overall_risk: string
  }
  hourly_forecast: HourlyForecast[]
}

interface RouteDetail {
  route_id: number
  coordinates: Coordinate[]
  checkpoints: Checkpoint[]
}

interface RouteMapProps {
  routes: RouteDetail[]
  recommendedRouteId: number | null
  selectedHour?: number
  departure?: string
}

const routeColors = ['blue', 'green', 'orange']

const getRiskColor = (risk: string): string => {
  switch (risk) {
    case 'Low':
      return '#22c55e'
    case 'Moderate':
      return '#eab308'
    case 'High':
      return '#f97316'
    case 'Severe':
      return '#ef4444'
    case 'No Travel':
      return '#7f1d1d'
    default:
      return '#9ca3af'
  }
}

function FitRoutes({ routes }: { routes: RouteDetail[] }) {
  const map = useMap()

  useEffect(() => {
    const points = routes.flatMap((route) =>
      route.coordinates.map(
        (point) =>
          [point.latitude, point.longitude] as [number, number]
      )
    )

    if (points.length === 0) return

    const timer = window.setTimeout(() => {
      map.invalidateSize()

      map.fitBounds(L.latLngBounds(points), {
        padding: [40, 40],
        maxZoom: 9,
      })
    }, 200)

    return () => window.clearTimeout(timer)
  }, [routes, map])

  return null
}

function WeatherHeatmap({
  routes,
  selectedHour,
  departure,
}: {
  routes: RouteDetail[]
  selectedHour: number
  departure: string
}) {
  if (!departure) return null

  const targetTime =
    new Date(departure).getTime() +
    selectedHour * 60 * 60 * 1000

  const heatPoints: {
    latitude: number
    longitude: number
    risk: string
    weather: HourlyForecast['weather']
  }[] = []

  routes.forEach((route) => {
    route.checkpoints.forEach((checkpoint) => {
      if (!checkpoint.hourly_forecast?.length) return
      if (checkpoint.checkpoint_number === 1) {
  console.log("FORECAST TIME DEBUG:", {
    targetTime: new Date(targetTime).toString(),
    firstForecast: checkpoint.hourly_forecast[0].forecast_time,
    lastForecast:
      checkpoint.hourly_forecast[
        checkpoint.hourly_forecast.length - 1
      ].forecast_time,
  })
}

      const closestForecast = checkpoint.hourly_forecast.reduce(
        (closest, current) => {
          const currentDifference = Math.abs(
            new Date(current.forecast_time).getTime() - targetTime
          )

          const closestDifference = Math.abs(
            new Date(closest.forecast_time).getTime() - targetTime
          )

          return currentDifference < closestDifference
            ? current
            : closest
        }
      )

      const difference = Math.abs(
        new Date(closestForecast.forecast_time).getTime() - targetTime
      )

      // Only display weather within one hour of the selected time.
      if (difference > 60 * 60 * 1000) return

      heatPoints.push({
          latitude: checkpoint.latitude,
          longitude: checkpoint.longitude,
          risk: closestForecast.risk.overall_risk,
          weather: closestForecast.weather,
      })
    })
  })
  console.table(
  heatPoints.map((point) => ({
    risk: point.risk,
    wind: point.weather.wind_speed_mph,
    rain: point.weather.rain_inches,
    snow: point.weather.snowfall_cm,
  }))
)
  const riskCounts = heatPoints.reduce((counts, point) => {
  counts[point.risk] = (counts[point.risk] || 0) + 1
  return counts
}, {} as Record<string, number>)

console.log("HEATMAP DEBUG:", {
  selectedHour,
  targetTime: new Date(targetTime).toLocaleString(),
  totalPoints: heatPoints.length,
  riskCounts,
})

  return (
    <>
      {heatPoints.map((point, index) => (
        <Circle
          key={`heat-${index}`}
          center={[point.latitude, point.longitude]}
          radius={18000}
          pathOptions={{
            color: getRiskColor(point.risk),
            fillColor: getRiskColor(point.risk),
            fillOpacity: 0.55,
            opacity: 0,
            weight: 0,
            className: 'weather-heat-spot',
          }}
        />
      ))}
    </>
  )
}

function RouteMap({
  routes,
  recommendedRouteId,
  selectedHour = 0,
  departure = '',
}: RouteMapProps) {
  const firstPoint = routes[0]?.coordinates[0]

  if (!firstPoint) {
    return <p>No route coordinates available.</p>
  }

  return (
    <MapContainer
      center={[firstPoint.latitude, firstPoint.longitude]}
      zoom={7}
      style={{
        height: '500px',
        width: '100%',
      }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      <FitRoutes routes={routes} />

      {/* Weather heatmap */}
      <WeatherHeatmap
        routes={routes}
        selectedHour={selectedHour}
        departure={departure}
      />

      {/* Route lines and checkpoint markers */}
      {routes.map((route, index) => (
        <div key={route.route_id}>
          <Polyline
            positions={route.coordinates.map((point) => [
              point.latitude,
              point.longitude,
            ])}
            pathOptions={{
              color:
                route.route_id === recommendedRouteId
                  ? '#16a34a'
                  : routeColors[index % routeColors.length],
              weight:
                route.route_id === recommendedRouteId ? 6 : 4,
            }}
          />

          {route.checkpoints.map((checkpoint) => (
            <Marker
              key={`${route.route_id}-${checkpoint.checkpoint_number}`}
              position={[
                checkpoint.latitude,
                checkpoint.longitude,
              ]}
              icon={L.divIcon({
                className: '',
                html: `
                  <div style="
                    background:${getRiskColor(checkpoint.risk.overall_risk)};
                    width:14px;
                    height:14px;
                    border-radius:50%;
                    border:2px solid white;
                  "></div>
                `,
                iconSize: [18, 18],
                iconAnchor: [9, 9],
              })}
            >
              <Popup>
                <strong>Route {route.route_id}</strong>
                <br />
                Checkpoint: {checkpoint.checkpoint_number}
                <br />
                Distance: {checkpoint.distance_miles} miles
                <br />
                Arrival: {checkpoint.estimated_arrival}
                <br />
                Risk: {checkpoint.risk.overall_risk}
              </Popup>
            </Marker>
          ))}
        </div>
      ))}
    </MapContainer>
  )
}

export default RouteMap
