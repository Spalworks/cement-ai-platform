import React, { useState } from 'react';
// Assuming you have Lucide icons available if you want to use them here

export default function ApplyAFForm({ onSubmit }) {
    
    // FIX: Initialize the state with all expected properties set to a numeric default (0).
    const [formData, setFormData] = useState({
        af_share_pct: 0, 
        feeder_rate_target: 0,
        kiln_temp_offset: 0,
        // Ensure all input 'name' attributes are included here
    });

    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;
        // Ensure the value is treated as a number for fields that require it
        const numericValue = name !== 'kiln_temp_offset' ? parseFloat(value) : parseFloat(value);
        
        setFormData(prev => ({
            ...prev,
            [name]: numericValue,
        }));
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        setIsSubmitting(true);
        
        // The parent component (Dashboard) handles the final axios call
        onSubmit(formData)
            .finally(() => {
                // The parent component handles closing the form and showing the result, 
                // but we reset the submission status here for safety if the form doesn't close.
                setIsSubmitting(false); 
            });
    };

    return (
        <form onSubmit={handleSubmit} className="space-y-6">
            <div className="space-y-4">
                
                {/* Alternative Fuel Share (%) */}
                <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1" htmlFor="af_share_pct">
                        AF Share Percentage (%)
                    </label>
                    <input
                        type="number"
                        id="af_share_pct"
                        name="af_share_pct"
                        value={formData.af_share_pct} // SAFE: Guaranteed to be 0 or a number
                        onChange={handleChange}
                        className="w-full p-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-blue-500 focus:border-blue-500"
                        placeholder="e.g., 25"
                        min="0"
                        max="100"
                        required
                    />
                </div>

                {/* Feeder Rate Target (t/h) */}
                <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1" htmlFor="feeder_rate_target">
                        New Feeder Rate Target (t/h)
                    </label>
                    <input
                        type="number"
                        id="feeder_rate_target"
                        name="feeder_rate_target"
                        value={formData.feeder_rate_target} // SAFE: Guaranteed to be 0 or a number
                        onChange={handleChange}
                        className="w-full p-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-blue-500 focus:border-blue-500"
                        placeholder="e.g., 460"
                        min="0"
                        required
                    />
                </div>
                 
                {/* Kiln Temp Offset (°C) */}
                <div>
                    <label className="block text-sm font-medium text-gray-300 mb-1" htmlFor="kiln_temp_offset">
                        Kiln Temp Offset (Increase/Decrease °C)
                    </label>
                    <input
                        type="number"
                        id="kiln_temp_offset"
                        name="kiln_temp_offset"
                        value={formData.kiln_temp_offset} // SAFE: Guaranteed to be 0 or a number
                        onChange={handleChange}
                        className="w-full p-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-blue-500 focus:border-blue-500"
                        placeholder="e.g., 10 (for +10°C) or -5 (for -5°C)"
                        required
                    />
                </div>
            </div>

            <button
                type="submit"
                disabled={isSubmitting}
                className="w-full bg-green-600 text-white font-semibold py-3 px-5 rounded-lg transition-all duration-300 hover:bg-green-700 disabled:bg-gray-500 focus:outline-none focus:ring-4 focus:ring-green-500/50"
            >
                {isSubmitting ? 'Applying Settings...' : 'Apply Correction Settings'}
            </button>
        </form>
    );
}