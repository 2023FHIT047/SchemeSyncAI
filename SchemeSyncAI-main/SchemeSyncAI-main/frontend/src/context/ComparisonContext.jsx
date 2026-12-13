import React, { createContext, useContext, useState } from 'react';
import { schemeApi } from '../api/schemeApi';

const ComparisonContext = createContext(null);

export const ComparisonProvider = ({ children }) => {
  // Selected schemes for comparison inside the chatbot (max 2)
  const [selectedSchemes, setSelectedSchemes] = useState([]);
  
  // Flag indicating if the dedicated comparison panel is open in main app area
  const [isComparing, setIsComparing] = useState(false);
  
  // The two schemes currently being compared
  const [activeComparisonSchemes, setActiveComparisonSchemes] = useState([]);
  const [detailedComparisonData, setDetailedComparisonData] = useState([]);
  const [loadingDetails, setLoadingDetails] = useState(false);
  
  // Signal to restore chatbot from minimized state
  const [restoreChatbotCount, setRestoreChatbotCount] = useState(0);

  const isSelected = (schemeId) => {
    return selectedSchemes.some(s => s.scheme_id === schemeId);
  };

  const toggleSelectScheme = (scheme) => {
    if (!scheme || !scheme.scheme_id) return;

    if (isSelected(scheme.scheme_id)) {
      setSelectedSchemes(prev => prev.filter(s => s.scheme_id !== scheme.scheme_id));
    } else {
      if (selectedSchemes.length >= 2) {
        // Prevent selecting more than two schemes
        alert("You can select a maximum of 2 schemes to compare. Please uncheck one scheme first.");
        return false;
      }
      setSelectedSchemes(prev => [...prev, scheme]);
    }
    return true;
  };

  const clearSelection = () => {
    setSelectedSchemes([]);
  };

  const openComparison = async (schemesToCompare = null) => {
    const targets = schemesToCompare || selectedSchemes;
    if (targets.length !== 2) {
      alert("Please select exactly 2 schemes to compare.");
      return;
    }

    setActiveComparisonSchemes(targets);
    setIsComparing(true);
    setLoadingDetails(true);

    try {
      // Fetch full backend records (including detailed application steps, guidelines, rules)
      const res = await schemeApi.compareSchemes([targets[0].scheme_id, targets[1].scheme_id]);
      if (res && res.compared_schemes && res.compared_schemes.length === 2) {
        const enriched = res.compared_schemes.map((s, idx) => {
          const target = targets.find(t => t.scheme_id === s.scheme_id) || targets[idx] || {};
          return {
            ...target,
            ...s,
            portal_path: target.portal_path || `/schemes/${s.scheme_id}`,
            benefits: s.benefit_amount ? `${s.benefit_amount} — ${s.short_description || ''}` : (target.benefits || s.short_description)
          };
        });
        setDetailedComparisonData(enriched);
      } else {
        // Fallback to chatbot serialized data
        setDetailedComparisonData(targets);
      }
    } catch (err) {
      console.warn("Failed to fetch full comparison details, using chatbot payload:", err);
      setDetailedComparisonData(targets);
    } finally {
      setLoadingDetails(false);
    }
  };

  const closeComparison = () => {
    setIsComparing(false);
  };

  const restoreChatbot = () => {
    setRestoreChatbotCount(prev => prev + 1);
  };

  return (
    <ComparisonContext.Provider
      value={{
        selectedSchemes,
        isSelected,
        toggleSelectScheme,
        clearSelection,
        isComparing,
        activeComparisonSchemes,
        detailedComparisonData,
        loadingDetails,
        openComparison,
        closeComparison,
        restoreChatbot,
        restoreChatbotCount,
      }}
    >
      {children}
    </ComparisonContext.Provider>
  );
};

export const useComparison = () => {
  const context = useContext(ComparisonContext);
  if (!context) {
    throw new Error('useComparison must be used within a ComparisonProvider');
  }
  return context;
};
