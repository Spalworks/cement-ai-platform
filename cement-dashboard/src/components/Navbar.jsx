// src/components/Navbar.jsx
export default function Navbar({ setPage, currentPage }) {
  
  // Helper function to determine the active class
  const getButtonClass = (pageName) => {
    // Base classes are the same for all buttons
    const baseClasses = "text-white text-base md:text-lg font-medium px-3 py-2 rounded-xl transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-70 whitespace-nowrap";
    
    // Active classes change based on the current page prop
    const activeClasses = "bg-blue-600 hover:bg-blue-700";
    
    // Inactive classes
    const inactiveClasses = "hover:bg-gray-700";

    return `${baseClasses} ${currentPage === pageName ? activeClasses : inactiveClasses}`;
  };

  return (
    <nav className="bg-gray-800 p-4 shadow-xl">
      {/* FIX: Use flex-wrap on mobile and md:justify-center to allow items to stack
        if the screen is too narrow, improving mobile usability.
        Use space-x-2 and space-y-2 for horizontal/vertical spacing.
      */}
      <div className="container mx-auto flex flex-wrap justify-center gap-4">
        
        <button
          onClick={() => setPage("dashboard")}
          // Use the dynamic class helper
          className={getButtonClass("dashboard")}
        >
          Dashboard
        </button>
        
        <button
          onClick={() => setPage("controlroom")}
          className={getButtonClass("controlroom")}
        >
          Control Panel
        </button>

        <button
          onClick={() => setPage("optimization")}
          className={getButtonClass("optimization")}
        >
          Optimization
        </button>
        
        <button
          onClick={() => setPage("reports")}
          className={getButtonClass("reports")}
        >
          Reports
        </button>
      </div>
    </nav>
  );
}