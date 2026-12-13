import React from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  ArrowLeftRight, MessageSquare, X, ExternalLink, ArrowRight, 
  CheckCircle2, FileText, Calendar, Building2, MapPin, 
  Tag, Award, Clock, Check, Sparkles, AlertCircle
} from 'lucide-react';
import { useComparison } from '../context/ComparisonContext';

export const SchemeComparisonPanel = () => {
  const navigate = useNavigate();
  const { 
    isComparing, 
    activeComparisonSchemes, 
    detailedComparisonData, 
    loadingDetails, 
    closeComparison, 
    restoreChatbot 
  } = useComparison();

  if (!isComparing) return null;

  // Prefer full detailed backend records if available, otherwise fallback to chatbot payload
  const schemes = (detailedComparisonData && detailedComparisonData.length === 2)
    ? detailedComparisonData
    : activeComparisonSchemes;

  if (!schemes || schemes.length < 2) {
    return (
      <div className="container" style={{ padding: '3rem 1.5rem', textAlign: 'center' }}>
        <div className="card" style={{ padding: '2rem' }}>
          <AlertCircle style={{ width: '2.5rem', height: '2.5rem', color: 'var(--accent-saffron)', margin: '0 auto 1rem' }} />
          <h3>Select Two Schemes to Compare</h3>
          <p style={{ color: 'var(--gray-600)', marginBottom: '1.5rem' }}>
            Please select exactly 2 schemes from the AI Assistant to view their side-by-side comparison.
          </p>
          <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'center' }}>
            <button className="btn btn-primary" onClick={restoreChatbot}>
              <MessageSquare size={16} /> Open AI Assistant
            </button>
            <button className="btn btn-outline" onClick={closeComparison}>
              Close
            </button>
          </div>
        </div>
      </div>
    );
  }

  const [schemeA, schemeB] = schemes;

  // Helper getters to guarantee verified data and "Not available" fallback
  const getName = (s) => s.scheme_name || 'Not available';
  
  const getCategory = (s) => s.sector_display || s.category_display || s.sector || s.category || 'Not available';
  
  const getSchemeType = (s) => {
    if (s.scheme_type_display) return s.scheme_type_display;
    if (s.scheme_type === 'CENTRAL') return 'Central Government';
    if (s.scheme_type === 'STATE') return 'State Government';
    return s.scheme_type || 'Not available';
  };

  const getState = (s) => {
    if (!s.applicable_state) return 'Not available';
    if (s.applicable_state.toLowerCase().includes('all india') || s.applicable_state.toLowerCase().includes('pan')) {
      return 'All India (Pan-India)';
    }
    return s.applicable_state;
  };

  const getBenefits = (s) => {
    const parts = [];
    if (s.benefit_amount) parts.push(s.benefit_amount);
    if (s.benefits && s.benefits !== s.benefit_amount) parts.push(s.benefits);
    if (!parts.length && s.short_description) parts.push(s.short_description);
    return parts.length > 0 ? parts.join(' — ') : 'Not available';
  };

  const getEligibilityRules = (s) => {
    if (!s) return [];
    if (Array.isArray(s.eligibility_rules)) {
      return s.eligibility_rules.map(r => {
        if (typeof r === 'string') return { text: r, isMandatory: false };
        const text = r.description || `${r.attribute || ''} ${r.operator || ''} ${r.value || ''}`.trim();
        return { text: text || 'Eligibility criterion', isMandatory: !!r.is_mandatory };
      }).filter(r => r.text);
    }
    return [];
  };

  const getRequiredDocuments = (s) => {
    if (!s) return [];
    if (Array.isArray(s.required_documents)) {
      return s.required_documents.map(d => {
        if (typeof d === 'string') return { name: d, isMandatory: false };
        return { name: d.document_name || 'Document', isMandatory: !!d.is_mandatory };
      }).filter(d => d.name);
    }
    return [];
  };

  const getProcess = (s) => {
    if (!s.application_process || !s.application_process.trim()) return 'Not available';
    return s.application_process;
  };

  const getDeadline = (s) => {
    if (s.application_deadline) {
      try {
        const d = new Date(s.application_deadline);
        if (!isNaN(d.getTime())) {
          return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
        }
      } catch (e) {
        // Fallback to raw string
      }
      return String(s.application_deadline);
    }
    return 'Not available';
  };

  const getApplicationLink = (s) => {
    return s.application_link || s.official_website || null;
  };

  const rulesA = getEligibilityRules(schemeA);
  const rulesB = getEligibilityRules(schemeB);
  const docsA = getRequiredDocuments(schemeA);
  const docsB = getRequiredDocuments(schemeB);

  // Compute differences between Scheme A and Scheme B
  const isDiffName = getName(schemeA).toLowerCase() !== getName(schemeB).toLowerCase();
  const isDiffCategory = getCategory(schemeA).toLowerCase() !== getCategory(schemeB).toLowerCase();
  const isDiffType = getSchemeType(schemeA).toLowerCase() !== getSchemeType(schemeB).toLowerCase();
  const isDiffState = getState(schemeA).toLowerCase() !== getState(schemeB).toLowerCase();
  const isDiffBenefits = getBenefits(schemeA).toLowerCase() !== getBenefits(schemeB).toLowerCase();
  const isDiffProcess = getProcess(schemeA).toLowerCase() !== getProcess(schemeB).toLowerCase();
  const isDiffDeadline = getDeadline(schemeA).toLowerCase() !== getDeadline(schemeB).toLowerCase();
  const isDiffRules = JSON.stringify(rulesA) !== JSON.stringify(rulesB);
  const isDiffDocs = JSON.stringify(docsA) !== JSON.stringify(docsB);
  const isDiffLinks = getApplicationLink(schemeA) !== getApplicationLink(schemeB);

  const handleNavigateDetail = (scheme) => {
    closeComparison();
    navigate(scheme.portal_path || `/schemes/${scheme.scheme_id}`);
  };

  return (
    <div className="scheme-comparison-page">
      <div className="container" style={{ padding: '2rem 1.5rem 4rem' }}>
        
        {/* Navigation & Control Header */}
        <div className="comparison-header">
          <div className="comparison-header-left">
            <div className="comparison-badge">
              <ArrowLeftRight size={14} /> Side-by-Side Scheme Comparison
            </div>
            <h1 className="comparison-title">Interactive Scheme Comparison</h1>
            <p className="comparison-subtitle">
              Comparing verified eligibility, financial benefits, required documentation, and application steps across our 3 supported sectors.
            </p>
          </div>
          <div className="comparison-header-actions">
            <button
              type="button"
              onClick={restoreChatbot}
              className="btn btn-outline comparison-btn-chat"
              title="Restore AI Assistant"
            >
              <MessageSquare size={16} />
              <span>Back to Chat</span>
            </button>
            <button
              type="button"
              onClick={closeComparison}
              className="btn btn-primary comparison-btn-close"
              title="Close Comparison and return to previous view"
            >
              <X size={16} />
              <span>Close Comparison</span>
            </button>
          </div>
        </div>

        {loadingDetails && (
          <div className="comparison-loading-banner">
            <span className="loading-spinner" style={{ width: '1rem', height: '1rem', borderWidth: '2px' }} />
            <span>Fetching in-depth official guidelines and rules for both schemes...</span>
          </div>
        )}

        {/* Top Cards for Scheme A & Scheme B */}
        <div className="comparison-overview-grid">
          <div className="comparison-card scheme-a">
            <div className="scheme-card-tag">Scheme 1</div>
            <h3 className="scheme-card-name">{getName(schemeA)}</h3>
            <div className="scheme-card-meta">
              <span className="badge badge-primary">{getCategory(schemeA)}</span>
              <span className="badge badge-outline">{getSchemeType(schemeA)}</span>
              <span className="badge badge-state">📍 {getState(schemeA)}</span>
            </div>
            <p className="scheme-card-desc">
              {schemeA.short_description || schemeA.description || 'Verified government welfare scheme.'}
            </p>
            <div className="scheme-card-actions">
              <button
                type="button"
                className="btn btn-sm btn-primary"
                onClick={() => handleNavigateDetail(schemeA)}
              >
                View Scheme Page <ArrowRight size={13} />
              </button>
              {getApplicationLink(schemeA) && (
                <a
                  href={getApplicationLink(schemeA)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn btn-sm btn-outline"
                >
                  Official Portal <ExternalLink size={13} />
                </a>
              )}
            </div>
          </div>

          <div className="comparison-vs-badge">
            <span>VS</span>
          </div>

          <div className="comparison-card scheme-b">
            <div className="scheme-card-tag">Scheme 2</div>
            <h3 className="scheme-card-name">{getName(schemeB)}</h3>
            <div className="scheme-card-meta">
              <span className="badge badge-primary">{getCategory(schemeB)}</span>
              <span className="badge badge-outline">{getSchemeType(schemeB)}</span>
              <span className="badge badge-state">📍 {getState(schemeB)}</span>
            </div>
            <p className="scheme-card-desc">
              {schemeB.short_description || schemeB.description || 'Verified government welfare scheme.'}
            </p>
            <div className="scheme-card-actions">
              <button
                type="button"
                className="btn btn-sm btn-primary"
                onClick={() => handleNavigateDetail(schemeB)}
              >
                View Scheme Page <ArrowRight size={13} />
              </button>
              {getApplicationLink(schemeB) && (
                <a
                  href={getApplicationLink(schemeB)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn btn-sm btn-outline"
                >
                  Official Portal <ExternalLink size={13} />
                </a>
              )}
            </div>
          </div>
        </div>

        {/* Detailed Comparison Table (10 Fields) */}
        <div className="comparison-table-wrapper">
          <table className="comparison-table">
            <thead>
              <tr>
                <th style={{ width: '22%' }}>Comparison Field</th>
                <th style={{ width: '39%' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <span className="table-header-pill">1</span>
                    <span>{getName(schemeA)}</span>
                  </div>
                </th>
                <th style={{ width: '39%' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <span className="table-header-pill">2</span>
                    <span>{getName(schemeB)}</span>
                  </div>
                </th>
              </tr>
            </thead>
            <tbody>

              {/* 1. Scheme Name */}
              <tr className={isDiffName ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <Tag size={15} className="field-icon" />
                    <strong>Scheme Name</strong>
                  </div>
                  {isDiffName && <span className="diff-tag">Distinct Schemes</span>}
                </td>
                <td className="field-val-cell">
                  <span className="cell-scheme-name">{getName(schemeA)}</span>
                </td>
                <td className="field-val-cell">
                  <span className="cell-scheme-name">{getName(schemeB)}</span>
                </td>
              </tr>

              {/* 2. Scheme Category / Sector */}
              <tr className={isDiffCategory ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <Award size={15} className="field-icon" />
                    <strong>Scheme Category</strong>
                  </div>
                  {isDiffCategory && <span className="diff-tag">Different Sectors</span>}
                </td>
                <td className={`field-val-cell ${isDiffCategory ? 'cell-highlight' : ''}`}>
                  <span className="badge badge-primary" style={{ fontSize: '0.825rem' }}>
                    {getCategory(schemeA)}
                  </span>
                </td>
                <td className={`field-val-cell ${isDiffCategory ? 'cell-highlight' : ''}`}>
                  <span className="badge badge-primary" style={{ fontSize: '0.825rem' }}>
                    {getCategory(schemeB)}
                  </span>
                </td>
              </tr>

              {/* 3. Scheme Type */}
              <tr className={isDiffType ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <Building2 size={15} className="field-icon" />
                    <strong>Scheme Type</strong>
                  </div>
                  {isDiffType && <span className="diff-tag">Key Difference</span>}
                </td>
                <td className={`field-val-cell ${isDiffType ? 'cell-highlight' : ''}`}>
                  <span style={{ fontWeight: 600 }}>🏛️ {getSchemeType(schemeA)}</span>
                </td>
                <td className={`field-val-cell ${isDiffType ? 'cell-highlight' : ''}`}>
                  <span style={{ fontWeight: 600 }}>🏛️ {getSchemeType(schemeB)}</span>
                </td>
              </tr>

              {/* 4. Applicable State */}
              <tr className={isDiffState ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <MapPin size={15} className="field-icon" />
                    <strong>Applicable State</strong>
                  </div>
                  {isDiffState && <span className="diff-tag">Key Difference</span>}
                </td>
                <td className={`field-val-cell ${isDiffState ? 'cell-highlight' : ''}`}>
                  <span className="badge badge-state" style={{ fontSize: '0.825rem' }}>
                    📍 {getState(schemeA)}
                  </span>
                </td>
                <td className={`field-val-cell ${isDiffState ? 'cell-highlight' : ''}`}>
                  <span className="badge badge-state" style={{ fontSize: '0.825rem' }}>
                    📍 {getState(schemeB)}
                  </span>
                </td>
              </tr>

              {/* 5. Benefits & Financial Assistance */}
              <tr className={isDiffBenefits ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <Sparkles size={15} className="field-icon" />
                    <strong>Benefits</strong>
                  </div>
                  {isDiffBenefits && <span className="diff-tag">Differs</span>}
                </td>
                <td className="field-val-cell">
                  {getBenefits(schemeA) === 'Not available' ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <div className="benefit-content">
                      <span className="benefit-text">{getBenefits(schemeA)}</span>
                    </div>
                  )}
                </td>
                <td className="field-val-cell">
                  {getBenefits(schemeB) === 'Not available' ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <div className="benefit-content">
                      <span className="benefit-text">{getBenefits(schemeB)}</span>
                    </div>
                  )}
                </td>
              </tr>

              {/* 6. Eligibility Criteria */}
              <tr className={isDiffRules ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <CheckCircle2 size={15} className="field-icon" />
                    <strong>Eligibility</strong>
                  </div>
                  {isDiffRules && <span className="diff-tag">Specific Criteria</span>}
                </td>
                <td className="field-val-cell">
                  {rulesA.length === 0 ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <ul className="comparison-rule-list">
                      {rulesA.map((rule, idx) => (
                        <li key={idx} className="rule-item">
                          <Check size={13} className="rule-check-icon" />
                          <span>{rule.text}</span>
                          {rule.isMandatory && <span className="mandatory-pill">Mandatory</span>}
                        </li>
                      ))}
                    </ul>
                  )}
                </td>
                <td className="field-val-cell">
                  {rulesB.length === 0 ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <ul className="comparison-rule-list">
                      {rulesB.map((rule, idx) => (
                        <li key={idx} className="rule-item">
                          <Check size={13} className="rule-check-icon" />
                          <span>{rule.text}</span>
                          {rule.isMandatory && <span className="mandatory-pill">Mandatory</span>}
                        </li>
                      ))}
                    </ul>
                  )}
                </td>
              </tr>

              {/* 7. Required Documents */}
              <tr className={isDiffDocs ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <FileText size={15} className="field-icon" />
                    <strong>Required Documents</strong>
                  </div>
                  {isDiffDocs && <span className="diff-tag">Differs</span>}
                </td>
                <td className="field-val-cell">
                  {docsA.length === 0 ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <div className="comparison-docs-wrap">
                      {docsA.map((doc, idx) => (
                        <span key={idx} className="doc-chip">
                          📄 {doc.name}
                          {doc.isMandatory && <span className="doc-mand">*</span>}
                        </span>
                      ))}
                    </div>
                  )}
                </td>
                <td className="field-val-cell">
                  {docsB.length === 0 ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <div className="comparison-docs-wrap">
                      {docsB.map((doc, idx) => (
                        <span key={idx} className="doc-chip">
                          📄 {doc.name}
                          {doc.isMandatory && <span className="doc-mand">*</span>}
                        </span>
                      ))}
                    </div>
                  )}
                </td>
              </tr>

              {/* 8. Application Process */}
              <tr className={isDiffProcess ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <Clock size={15} className="field-icon" />
                    <strong>Application Process</strong>
                  </div>
                  {isDiffProcess && <span className="diff-tag">Distinct Steps</span>}
                </td>
                <td className="field-val-cell">
                  {getProcess(schemeA) === 'Not available' ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <p className="process-text">{getProcess(schemeA)}</p>
                  )}
                </td>
                <td className="field-val-cell">
                  {getProcess(schemeB) === 'Not available' ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <p className="process-text">{getProcess(schemeB)}</p>
                  )}
                </td>
              </tr>

              {/* 9. Application Deadline */}
              <tr className={isDiffDeadline ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <Calendar size={15} className="field-icon" />
                    <strong>Application Deadline</strong>
                  </div>
                  {isDiffDeadline && <span className="diff-tag">Differs</span>}
                </td>
                <td className={`field-val-cell ${isDiffDeadline ? 'cell-highlight' : ''}`}>
                  {getDeadline(schemeA) === 'Not available' ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <span className="deadline-badge">📅 {getDeadline(schemeA)}</span>
                  )}
                </td>
                <td className={`field-val-cell ${isDiffDeadline ? 'cell-highlight' : ''}`}>
                  {getDeadline(schemeB) === 'Not available' ? (
                    <span className="not-available">Not available</span>
                  ) : (
                    <span className="deadline-badge">📅 {getDeadline(schemeB)}</span>
                  )}
                </td>
              </tr>

              {/* 10. Official Application Link */}
              <tr className={isDiffLinks ? 'diff-row' : ''}>
                <td className="field-label-cell">
                  <div className="field-label-wrapper">
                    <ExternalLink size={15} className="field-icon" />
                    <strong>Official Application Link</strong>
                  </div>
                </td>
                <td className="field-val-cell">
                  {getApplicationLink(schemeA) ? (
                    <a
                      href={getApplicationLink(schemeA)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="link-official-btn"
                    >
                      Visit Official Portal <ExternalLink size={13} />
                    </a>
                  ) : (
                    <span className="not-available">Not available</span>
                  )}
                </td>
                <td className="field-val-cell">
                  {getApplicationLink(schemeB) ? (
                    <a
                      href={getApplicationLink(schemeB)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="link-official-btn"
                    >
                      Visit Official Portal <ExternalLink size={13} />
                    </a>
                  ) : (
                    <span className="not-available">Not available</span>
                  )}
                </td>
              </tr>

            </tbody>
          </table>
        </div>

        {/* Bottom Floating/Docked Assistance Banner */}
        <div className="comparison-bottom-bar">
          <div className="comparison-bottom-text">
            <MessageSquare size={18} style={{ color: 'var(--accent-emerald)' }} />
            <span>Have questions or want to check eligibility for either scheme?</span>
          </div>
          <div style={{ display: 'flex', gap: '0.75rem' }}>
            <button
              type="button"
              onClick={restoreChatbot}
              className="btn btn-primary btn-sm"
            >
              Ask AI Assistant
            </button>
            <button
              type="button"
              onClick={closeComparison}
              className="btn btn-outline btn-sm"
            >
              Return to Previous Page
            </button>
          </div>
        </div>

      </div>
    </div>
  );
};

export default SchemeComparisonPanel;
