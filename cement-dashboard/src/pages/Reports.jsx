// src/pages/Reports.jsx
import { useState } from "react";
import { Download, Calendar, Filter } from "lucide-react"; // Added Filter icon

export default function Reports() {
  const [reports] = useState([
    { id: 1, title: "Energy Consumption - August 2025", date: "2025-08-25", type: "PDF" },
    { id: 2, title: "Kiln Performance Report", date: "2025-08-24", type: "Excel" },
    { id: 3, title: "CO2 Emissions Trend", date: "2025-08-22", type: "PDF" },
    { id: 4, title: "Motor Load Analysis Q3", date: "2025-08-15", type: "Excel" },
    { id: 5, title: "Feeder Rate Daily Log", date: "2025-08-10", type: "CSV" },
  ]);

  return (
    // Responsive padding
    <div className="container mx-auto p-4 sm:p-8 text-gray-100">
      <h1 className="text-2xl sm:text-3xl font-extrabold text-center mb-8 sm:mb-10 text-cyan-400">
        Reports 📄
      </h1>

      <div className="bg-gray-800 shadow-2xl rounded-2xl p-4 sm:p-6">
        <p className="text-base sm:text-lg text-center mb-6 text-gray-300">
          Historical operational reports and data analysis.
        </p>

        {/* Filters - RESPONSIVE STACKING */}
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4 mb-6 p-4 bg-gray-700/50 rounded-lg">
          
          {/* Date Input */}
          <div className="flex items-center space-x-3 w-full sm:w-auto">
            <Calendar className="w-5 h-5 text-cyan-400 flex-shrink-0" />
            <input
              type="date"
              className="bg-gray-600 rounded-lg p-2 text-gray-200 w-full focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500 transition-colors"
            />
          </div>
          
          {/* Filter Button */}
          <button className="bg-cyan-500 hover:bg-cyan-600 text-white px-6 py-2 rounded-lg shadow-lg font-semibold flex items-center justify-center transition-all duration-300">
            <Filter className="w-4 h-4 mr-2" />
            Filter Reports
          </button>
        </div>

        {/* Report List - FIX: WRAP TABLE IN SCROLLABLE DIV */}
        <div className="overflow-x-auto rounded-lg border border-gray-700">
          <table className="min-w-full divide-y divide-gray-700">
            <thead className="bg-gray-700 text-gray-300">
              <tr>
                <th className="py-3 px-4 text-left whitespace-nowrap text-sm sm:text-base">Report Title</th>
                <th className="py-3 px-4 text-left whitespace-nowrap text-sm sm:text-base">Date</th>
                <th className="py-3 px-4 text-center whitespace-nowrap text-sm sm:text-base">Type</th>
                <th className="py-3 px-4 text-center whitespace-nowrap text-sm sm:text-base">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-700">
              {reports.map((report) => (
                <tr key={report.id} className="hover:bg-gray-700/40 transition-colors duration-200">
                  <td className="py-3 px-4 text-sm sm:text-base">{report.title}</td>
                  <td className="py-3 px-4 text-sm sm:text-base whitespace-nowrap text-gray-400">{report.date}</td>
                  <td className="py-3 px-4 text-center text-sm sm:text-base">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium 
                      ${report.type === 'PDF' ? 'bg-red-500/20 text-red-300' : 
                        report.type === 'Excel' ? 'bg-green-500/20 text-green-300' : 'bg-blue-500/20 text-blue-300'}`}>
                      {report.type}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-center">
                    <button className="flex items-center justify-center bg-cyan-500 hover:bg-cyan-600 px-3 py-1 rounded-lg text-white text-sm transition-all duration-300 shadow-md">
                      <Download className="w-4 h-4 mr-1 sm:mr-2" /> Download
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <p className="mt-6 text-xs sm:text-sm text-gray-400 text-center">
          Note: Use the horizontal scrollbar on small devices to view all table columns.
        </p>
      </div>
    </div>
  );
}