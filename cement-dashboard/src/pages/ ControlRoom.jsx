import React, { useEffect, useState } from "react";
import { Card, CardContent } from "../components/ui/card";
import { Progress } from "../components/ui/progress";

const ControlRoom = () => {
  const [sensorData, setSensorData] = useState(null);

  // ✅ Fetch live data
  useEffect(() => {
    const fetchLiveData = async () => {
      try {
        console.log("Fetching live data...", process.env.REACT_APP_BACKEND_URL);
        const response = await fetch(
          `${process.env.REACT_APP_BACKEND_URL}/live-predict`
        );

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const resData = await response.json();
        console.log("Received live data:", resData);
        setSensorData(resData);
      } catch (error) {
        console.error("Error fetching live data:", error);
      }
    };

    fetchLiveData();

    const interval = setInterval(fetchLiveData, 10000);
    return () => clearInterval(interval);
  }, []);

  // ✅ Before data arrives
  if (!sensorData) {
    return (
      <div className="p-8 text-center text-gray-600 text-lg">
        ⏳ Fetching live Vertex AI data...
      </div>
    );
  }

  console.log("Rendering ControlRoom with sensorData:", sensorData.input_data);

  const safeFixed = (value, digits = 2) =>
    typeof value === "number" && !isNaN(value) ? value.toFixed(digits) : "N/A";

  const metrics = sensorData?.optimization_result || {};

  return (
    <div className="p-4 sm:p-6 md:p-8 bg-gray-50 min-h-screen">
      <h1 className="text-2xl sm:text-3xl font-bold mb-6 sm:mb-8 text-gray-800 text-center">
        🏭 Cement Plant Control Room (Live)
      </h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 sm:gap-8">
        {/* 🔹 Left: Live Input Data */}
        <Card className="shadow-lg border-l-4 border-blue-500">
          <CardContent>
            <h2 className="text-xl sm:text-2xl font-semibold mb-4 text-blue-700">
              🔧 Live Sensor Readings
            </h2>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {Object.entries(sensorData.input_data)
                .filter(
                  ([key]) =>
                    typeof sensorData[key] !== "object" &&
                    key !== "created_at" &&
                    key !== "timestamp" &&
                    key !== "sensor_id"
                )
                .map(([key, value]) => (
                  <div
                    key={key}
                    className="bg-white p-3 rounded-lg border shadow-sm"
                  >
                    <p className="text-xs sm:text-sm text-gray-500 break-words">
                      {key}
                    </p>
                    <p className="font-medium text-gray-800 text-sm sm:text-base">
                      {typeof value === "number" ? safeFixed(value) : value}
                    </p>
                  </div>
                ))}
            </div>
          </CardContent>
        </Card>

        {/* 🔹 Right: Metrics Section */}
        <div className="space-y-6">
          {/* 🔸 Kiln Temperature */}
          <Card className="shadow-lg border-l-4 border-orange-500">
            <CardContent>
              <h2 className="text-xl sm:text-2xl font-semibold mb-4 text-orange-700 text-center sm:text-left">
                🔥 Kiln Temperature
              </h2>
              <p className="text-5xl sm:text-6xl font-bold text-center text-orange-600">
                {safeFixed(sensorData.optimization_result.metrics.predicted_kiln_temp)}°C
              </p>
              <p className="text-center text-gray-500 mt-2 text-sm sm:text-base">
                Last Updated:{" "}
                {sensorData.input_data.timestamp
                  ? new Date(sensorData.input_data.timestamp).toLocaleTimeString()
                  : "N/A"}
              </p>
            </CardContent>
          </Card>

          {/* 🔸 Optimized Fuel Mix */}
          <Card className="shadow-lg border-l-4 border-green-500">
            <CardContent>
              <h2 className="text-lg sm:text-xl font-semibold mb-4 text-green-700">
                ♻️ Optimized Fuel Mix (Energy Share %)
              </h2>

              {sensorData.optimization_result.metrics.fuel_mix && sensorData.optimization_result.metrics.fuel_mix.length > 0 ? (
                <div className="space-y-4">
                  {sensorData.optimization_result.metrics.fuel_mix.map((fuel, index) => (
                    <div key={index}>
                      <div className="flex justify-between text-xs sm:text-sm font-medium text-gray-700 mb-1">
                        <span>{fuel.Fuel}</span>
                        <span>{safeFixed(fuel["Energy_share_%"], 2)}%</span>
                      </div>
                      <Progress
                        value={Math.min(fuel["Energy_share_%"], 100)}
                        className="h-2"
                      />
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-gray-500 text-sm">
                  No fuel mix data available.
                </p>
              )}
            </CardContent>
          </Card>

          {/* 🔸 Optimization Metrics */}
          <Card className="shadow-lg border-l-4 border-emerald-500">
            <CardContent>
              <h2 className="text-lg sm:text-xl font-semibold mb-4 text-emerald-700">
                📊 Optimization Metrics
              </h2>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="p-3 bg-emerald-50 rounded-xl">
                  <p className="text-sm text-gray-600">Cost per GJ (₹)</p>
                  <p className="text-lg font-semibold text-emerald-800">
                    {safeFixed(sensorData.optimization_result.metrics.cost_per_GJ)}
                  </p>
                </div>

                <div className="p-3 bg-emerald-50 rounded-xl">
                  <p className="text-sm text-gray-600">CO₂ Emission per GJ (kg)</p>
                  <p className="text-lg font-semibold text-emerald-800">
                    {safeFixed(sensorData.optimization_result.metrics.CO2_emission_per_GJ)}
                  </p>
                </div>

                <div className="p-3 bg-emerald-50 rounded-xl">
                  <p className="text-sm text-gray-600">Cost Saving vs Coal (%)</p>
                  <p className="text-lg font-semibold text-emerald-800">
                    {safeFixed(sensorData.optimization_result.metrics["cost_saving_vs_coal_%"])}

                  </p>
                </div>

                <div className="p-3 bg-emerald-50 rounded-xl">
                  <p className="text-sm text-gray-600">CO₂ Saving vs Coal (%)</p>
                  <p className="text-lg font-semibold text-emerald-800">
                    {safeFixed(sensorData.optimization_result.metrics["CO2_saving_vs_coal_%"])}
                  </p>
                </div>

                <div className="p-3 bg-emerald-50 rounded-xl sm:col-span-2">
                  <p className="text-sm text-gray-600">Quality Score</p>
                  <p className="text-lg font-semibold text-emerald-800">
                    {safeFixed(sensorData.optimization_result.metrics.quality_score)}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* 🔸 System Status */}
          <Card className="shadow-lg border-l-4 border-indigo-500">
            <CardContent>
              <h2 className="text-lg sm:text-xl font-semibold mb-2 text-indigo-700">
                🧠 System Status
              </h2>
              <p className="text-sm sm:text-base text-green-600">
                Live data stream active and stable.
              </p>
              <p className="text-xs text-gray-500 mt-1">
                Sensor ID: {sensorData.sensor_id} <br />
                Last Sync: {new Date().toLocaleTimeString()}
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default ControlRoom;
