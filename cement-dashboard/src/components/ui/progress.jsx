export const Progress = ({ value, className }) => (
  <div className={`w-full bg-gray-200 rounded-full h-2 ${className || ""}`}>
    <div
      className="bg-green-500 h-2 rounded-full transition-all duration-500"
      style={{ width: `${Math.min(value, 100)}%` }}
    ></div>
  </div>
);
