import { useEffect, useState } from "react";
// Assuming ChartCard is now imported from a file that contains the white theme styling
import ChartCard from "../components/ChartCard"; 
import ChatBotPopup from "./ChatBotPopup";
import axios from "axios";
import ApplyAFForm from "../components/ApplyAFForm";

// Icons
import {
  Thermometer,
  Loader,
  Feather,
  CloudFog,
  Zap,
  AlertTriangle,
  Lightbulb,
  Bot,
  X,
  Wrench,
  CheckCircle,
  AlertCircle,
} from "lucide-react";

// --- REFINED: Operational Status Banner Component (Ultra-Clean) ---
function OperationalStatusBanner({ hasAlerts }) {
  const status = hasAlerts ? "ALERT" : "OPERATIONAL";
  // Very subtle colors
  const color = hasAlerts
    ? "bg-red-50 text-red-600 border-red-200"
    : "bg-green-50 text-green-600 border-green-200";
  const Icon = hasAlerts ? AlertTriangle : CheckCircle;

  return (
    <div
      // Shadow removed, focusing on subtle background and border
      className={`p-4 rounded-lg flex items-center justify-between border ${color} font-semibold text-base mb-8`}
    >
      <div className="flex items-center">
        <Icon className="w-5 h-5 mr-3" />
        <span className="text-gray-900">System Status: </span>
        <span className="ml-2 **font-bold**">{status}</span>
      </div>
    </div>
  );
}

// --- REFINED: KPI Card Component (Minimalist) ---
function KpiCard({ title, value, unit, icon, colorClass }) {
  const IconComponent = icon;
  return (
    // Background is white, NO border, just a subtle shadow for elevation
    <div className="bg-white rounded-lg p-5 flex items-center space-x-4 shadow-sm hover:shadow-md transition-shadow duration-200">
      {/* Icon uses a pastel background for color */}
      <div
        className={`p-3 rounded-md ${colorClass} bg-opacity-30`}
      >
        <IconComponent size={20} />
      </div>
      <div>
        <h2 className="text-sm font-medium text-gray-500">{title}</h2>
        <p className="text-2xl font-bold text-gray-900">
          {value} <span className="text-lg text-gray-500 font-normal">{unit}</span>
        </p>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [data, setData] = useState({
    kilnTemp: 0,
    motorLoad: 0,
    feederRate: 0,
    emissions: 0,
    grindingPower: 0,
    alerts: [],
    recommendations: [],
  });

  const [history, setHistory] = useState([]);

  const [isChatOpen, setIsChatOpen] = useState(false);
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [correctionResult, setCorrectionResult] = useState(null);

  // Data Fetching (Logic remains the same)
  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        console.log("Fetching live data...",process.env.REACT_APP_BACKEND_URL);
        const response = await fetch(
          `${process.env.REACT_APP_BACKEND_URL}/receiving-live-data`
        );
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const resData = await response.json();
        console.log("Received data:", resData);

        setData((prev) => ({
          ...prev,
          kilnTemp: resData.input_data.kiln_temp,
          motorLoad: resData.input_data.motor_load,
          feederRate: resData.input_data.feeder_rate,
          emissions: resData.input_data.emissions,
          grindingPower: resData.input_data.grinding_power,
  
        }));

        setHistory((prev) => [
          ...prev.slice(-19),
          {
            kilnTemp: resData.input_data.kiln_temp,
            motorLoad: resData.input_data.motor_load,
            feederRate: resData.input_data.feeder_rate,
            emissions: resData.input_data.emissions,
            grindingPower: resData.input_data.grinding_power,
            time: new Date().toLocaleTimeString(),
          },
        ]);
      } catch (error) {
        console.error("Error fetching live data:", error);
      }
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const handleApplyCorrection = async (formData) => {
    setCorrectionResult({ status: "pending", message: "Applying settings..." });
    try {
      const response = await axios.post(
        `${process.env.REACT_APP_BACKEND_URL}/apply-correction`,
        formData
      );

      if (response.data.success) {
        setCorrectionResult({
          status: "success",
          message: response.data.message || "Correction applied successfully!",
        });
      } else {
        throw new Error(response.data.message || "Unknown error");
      }
    } catch (error) {
      console.error("Error applying correction:", error);
      setCorrectionResult({
        status: "error",
        message: error.message || "Failed to apply correction.",
      });
    } finally {
      setTimeout(() => {
        setIsFormOpen(false);
        setTimeout(() => setCorrectionResult(null), 500000);
      }, 3000);
    }
  };

  return (
    // Use an off-white background for the body
    <div className="bg-gray-100 text-gray-900 min-h-screen">
      
      {/* --- Main Content Container --- */}
      <main className="max-w-7xl mx-auto p-6 lg:p-10">
        <h1 className="text-3xl font-extrabold text-gray-900 mb-6 tracking-tight">
          IoT Process Dashboard
        </h1>

        <OperationalStatusBanner hasAlerts={data.alerts.length > 0} />

        {/* --- KPI Cards Grid --- */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-5 mb-10">
          <KpiCard
            title="Kiln Temp"
            value={data.kilnTemp.toFixed(1)}
            unit="°C"
            icon={Thermometer}
            colorClass="text-red-600 bg-red-100"
          />
          <KpiCard
            title="Motor Load"
            value={data.motorLoad.toFixed(1)}
            unit="%"
            icon={Loader}
            colorClass="text-blue-600 bg-blue-100"
          />
          <KpiCard
            title="Feeder Rate"
            value={data.feederRate.toFixed(1)}
            unit="t/h"
            icon={Feather}
            colorClass="text-green-600 bg-green-100"
          />
          <KpiCard
            title="Emissions"
            value={data.emissions.toFixed(2)}
            unit="ppm"
            icon={CloudFog}
            colorClass="text-gray-600 bg-gray-100"
          />
          <KpiCard
            title="Grinding Power"
            value={data.grindingPower.toFixed(1)}
            unit="kW"
            icon={Zap}
            colorClass="text-yellow-600 bg-yellow-100"
          />
        </section>

        {/* --- Charts and Sidebar Content Grid --- */}
        <section className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-10">
          
          {/* Charts (Two columns) */}
          <div className="lg:col-span-2 space-y-8">
            <ChartCard
              title="Kiln Temp Trend (°C)"
              data={history}
              dataKey="kilnTemp"
              color="#ef4444" // Red line
              max={1500}
            />

            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              <ChartCard
                title="Motor Load (%)"
                data={history}
                dataKey="motorLoad"
                color="#3b82f6" // Blue line
                max={100}
              />
              <ChartCard
                title="Feeder Rate (t/h)"
                data={history}
                dataKey="feederRate"
                color="#22c55e" // Green line
                max={500}
              />
              <ChartCard
                title="Grinding Power (kW)"
                data={history}
                dataKey="grindingPower"
                color="#facc15" // Yellow line
                max={500}
              />
            </div>
          </div>

          {/* Alerts & Actions (One column) */}
          <div className="lg:col-span-1 space-y-5">
            {/* Alerts Section - White card, subtle shadow */}
            <div className="bg-white rounded-lg p-6 shadow-sm">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <AlertTriangle className="text-red-500 mr-2 w-5 h-5 flex-shrink-0" />
                Active Alerts
              </h2>
              {data.alerts.length > 0 ? (
                <ul className="space-y-3">
                  {data.alerts.map((alert, i) => (
                    <li
                      key={i}
                      // Use a very light, friendly look for the alert message
                      className="flex items-start p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm"
                    >
                      <AlertCircle className="w-4 h-4 mr-2 mt-0.5 flex-shrink-0" />
                      <span>{alert}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500 text-center py-4 text-sm bg-gray-50 rounded-md">
                  No active alerts.
                </p>
              )}
            </div>

            {/* Recommendations Section */}
            <div className="bg-white rounded-lg p-6 shadow-sm">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Lightbulb className="text-green-600 mr-2 w-5 h-5 flex-shrink-0" />
                AI Recommendations
              </h2>
              {data.recommendations.length > 0 ? (
                <ul className="space-y-3">
                  {data.recommendations.map((rec, i) => (
                    <li
                      key={i}
                      className="flex items-start p-3 bg-green-50 border border-green-200 rounded-md text-green-800 text-sm"
                    >
                      <span
                        className={`font-bold mr-2 ${
                          rec.priority === "High"
                            ? "text-red-600"
                            : "text-yellow-700"
                        }`}
                      >
                        ({rec.priority})
                      </span>
                      <span>{rec.recommendation}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500 text-center py-4 text-sm bg-gray-50 rounded-md">
                  No recommendations at this time.
                </p>
              )}
            </div>

            {/* Corrective Actions Section */}
            <div className="bg-white rounded-lg p-6 shadow-sm">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Wrench className="text-blue-600 mr-2 w-5 h-5 flex-shrink-0" />
                Corrective Actions
              </h2>
              <p className="text-gray-600 mb-4 text-sm">
                Apply manual adjustments to Alternative Fuel (AF) parameters.
              </p>
              <button
                onClick={() => setIsFormOpen(true)}
                className="w-full bg-blue-600 text-white font-semibold py-2.5 px-5 rounded-md transition-all duration-300 hover:bg-blue-700 focus:ring-2 focus:ring-blue-500/50 text-sm"
              >
                Adjust AF Parameters
              </button>
            </div>
          </div>
        </section>
      </main>

      {/* --- Floating Action Button for ChatBot (Smaller and less intrusive) --- */}
      <button
        onClick={() => setIsChatOpen(true)}
        className="fixed bottom-6 right-6 z-50 bg-blue-600 text-white p-3 rounded-full shadow-lg transition-all hover:bg-blue-700 hover:scale-105"
        aria-label="Open AI Assistant"
      >
        <Bot size={22} />
      </button>

      {/* --- Modal Logic (using white background) --- */}
      {isChatOpen && (
        <ChatBotPopup isOpen={isChatOpen} onClose={() => setIsChatOpen(false)} />
      )}

      {isFormOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/50 backdrop-blur-sm p-4">
          <div className="bg-white p-8 rounded-lg shadow-2xl w-full max-w-lg relative">
            <button
              onClick={() => {
                setIsFormOpen(false);
                setCorrectionResult(null);
              }}
              className="absolute top-4 right-4 text-gray-500 hover:text-gray-900"
            >
              <X size={24} />
            </button>
            <h2 className="text-xl font-bold text-gray-900 mb-6">
              Apply Alternative Fuel Correction
            </h2>

            {!correctionResult ? (
              <ApplyAFForm onSubmit={handleApplyCorrection} />
            ) : (
              <div className="flex flex-col items-center justify-center h-48">
                {correctionResult.status === "pending" && (
                  <>
                    <Loader className="animate-spin text-blue-600" size={48} />
                    <p className="mt-4 text-lg text-gray-600">
                      {correctionResult.message}
                    </p>
                  </>
                )}
                {correctionResult.status === "success" && (
                  <>
                    <CheckCircle className="text-green-600" size={48} />
                    <p className="mt-4 text-lg text-gray-900">
                      {correctionResult.message}
                    </p>
                  </>
                )}
                {correctionResult.status === "error" && (
                  <>
                    <AlertCircle className="text-red-600" size={48} />
                    <p className="mt-4 text-lg text-red-700">
                      {correctionResult.message}
                    </p>
                  </>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}