
import React, { useState, useEffect, useRef, useCallback } from 'react';
const PatientCard = React.memo(({ patient, laneId, onUpdate, onAction, isBeingDragged }) => {
  const [isEditing, setIsEditing] = useState(null);
  const [isQuickActionsOpen, setIsQuickActionsOpen] = useState(false);
  const cardRef = useRef(null);

  const handleEditChange = (field, e) => {
    onUpdate(laneId, patient.id, { [field]: e.target.value });
  };

  const handlePriorityToggle = () => {
    const currentIndex = PRIORITIES.indexOf(patient.priority);
    const nextIndex = (currentIndex + 1) % PRIORITIES.length;
    onUpdate(laneId, patient.id, { priority: PRIORITIES[nextIndex] });
  };

  const handleRiskToggle = (key) => {
    onUpdate(laneId, patient.id, { risk: { ...patient.risk, [key]: !patient.risk[key] } });
  };

  // Open Quick Actions (right-click)
  const handleContextMenu = (e) => {
    e.preventDefault(); 
    setIsQuickActionsOpen(true);
  };
  
  // Close Quick Actions menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (cardRef.current && !cardRef.current.contains(event.target)) {
        setIsQuickActionsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const timeInLane = ((Date.now() - patient.arrivedAt) / 60000); // Minutes

  return (
    <div
      ref={cardRef}
      id={patient.id}
      draggable="true"
      // REQUIRED MICRO-INTERACTION: Haptics feel on grab
      onDragStart={(e) => {
        // Set data for DND: patient ID and original lane ID
        e.dataTransfer.setData('text/plain', JSON.stringify({ id: patient.id, sourceLane: laneId }));
        // Haptics/Visual feedback on grab (scale/shadow/ring)
        e.currentTarget.classList.add('scale-[1.03]', 'shadow-2xl', 'opacity-90', 'ring-4', 'ring-blue-400');
      }}
      onDragEnd={(e) => {
        // Haptics/Visual feedback cleanup
        e.currentTarget.classList.remove('scale-[1.03]', 'shadow-2xl', 'opacity-90', 'ring-4', 'ring-blue-400');
      }}
      // REQUIRED MICRO-INTERACTION: Quick Actions on right-click
      onContextMenu={handleContextMenu}
      className={`
        patient-card relative p-4 mb-3 bg-white border-l-4 rounded-xl shadow-lg cursor-grab 
        transition-all duration-300 ease-in-out hover:shadow-xl hover:scale-[1.01]
        ${isBeingDragged ? 'opacity-50' : ''}
        ${patient.priority === 'High' ? 'border-red-500' :
          patient.priority === 'Medium' ? 'border-orange-500' : 'border-green-500'}
      `}
    >
      {/* Quick Actions Menu */}
      {isQuickActionsOpen && (
        <QuickActionsMenu
          patient={patient}
          laneId={laneId}
          onAction={onAction}
          onClose={() => setIsQuickActionsOpen(false)}
        />
      )}

      {/* Card Content */}
      <div className="flex justify-between items-start mb-2">
        <h3 className="text-lg font-bold text-gray-800">{patient.name}</h3>
        <span className="text-sm text-gray-500 font-mono" title="Time in Lane">{timeInLane.toFixed(0)} min</span>
      </div>

      <div className="text-sm text-gray-600 mb-3">
        <label className="font-semibold block mb-1">Complaint/Notes:</label>
        {/* REQUIRED: Inline edit card fields (Complaint) */}
        {isEditing === 'complaint' ? (
          <input
            type="text"
            value={patient.complaint}
            onChange={(e) => handleEditChange('complaint', e)}
            onBlur={() => setIsEditing(null)}
            onKeyDown={(e) => e.key === 'Enter' && setIsEditing(null)}
            className="w-full p-1 border-b border-blue-400 focus:outline-none"
            autoFocus
          />
        ) : (
          <p onClick={() => setIsEditing('complaint')} className="hover:bg-blue-50/50 rounded-md p-1 -m-1 transition-colors duration-150">
            {patient.complaint || 'Click to Add Complaint...'}
          </p>
        )}
      </div>

      <div className="flex flex-wrap gap-2 pt-2 border-t border-gray-100">
        {/* REQUIRED: Priority Status Chip (Clickable for inline edit) */}
        <div onClick={handlePriorityToggle} className="cursor-pointer">
          <StatusChip type="priority" value={patient.priority} />
        </div>

        {/* REQUIRED: Risk Status Chips (Clickable for inline edit) */}
        {Object.entries(patient.risk).map(([key, value]) => (
          <div key={key} onClick={() => handleRiskToggle(key)} className="cursor-pointer">
            <StatusChip type="risk" value={value ? key.toUpperCase() : key} />
          </div>
        ))}
      </div>
    </div>
  );
});

export default PatientCard;