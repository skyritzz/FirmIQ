import React, { useState } from 'react';
import { ChevronDown, ChevronUp, FileText, Check, Edit2, X, AlertCircle } from 'lucide-react';

interface ExtractionTableProps {
  rows: any[];
  fields: string[];
}

const ExtractionCellUI = ({ cell, isExpanded, toggleExpand }: { cell: any, isExpanded: boolean, toggleExpand: () => void }) => {
  const isNotFound = !cell || cell.confidence === 'Insufficient Evidence' || cell.extracted_value === 'Not Found';
  const hasLogId = cell && cell.extraction_log_id != null;
  
  const [reviewState, setReviewState] = useState<'unverified' | 'verified' | 'corrected'>(
    cell?.human_label === 'correct' ? 'verified' :
    cell?.human_label === 'incorrect' ? 'corrected' : 'unverified'
  );
  
  const initialDisplay = cell?.human_label === 'incorrect' && cell?.corrected_value 
    ? cell.corrected_value 
    : (cell ? cell.extracted_value : '');
    
  const [displayValue, setDisplayValue] = useState(initialDisplay);
  const [originalValue] = useState(cell ? cell.extracted_value : '');
  
  const [isEditing, setIsEditing] = useState(false);
  const [editValue, setEditValue] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleReview = async (label: 'correct' | 'incorrect', correctedValue?: string) => {
    if (!hasLogId) return;
    setIsSubmitting(true);
    setErrorMsg(null);
    try {
      const res = await fetch(`/api/extraction-logs/${cell.extraction_log_id}/review`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          human_label: label,
          corrected_value: correctedValue || null,
          reviewed_by: 'current_user' // Hardcoded placeholder until auth is built
        })
      });
      if (!res.ok) {
        throw new Error('Failed to save review');
      }
      
      if (label === 'correct') {
        setReviewState('verified');
      } else {
        setReviewState('corrected');
        setDisplayValue(correctedValue || '');
      }
      setIsEditing(false);
    } catch (err: any) {
      setErrorMsg(err.message || 'Error saving review');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isNotFound) {
    return (
      <div 
        className={`group relative rounded-md -m-2 p-2 cursor-pointer transition-colors ${isExpanded ? 'bg-firmiq-bg' : 'hover:bg-firmiq-bg/60'}`}
        onClick={toggleExpand}
      >
        <div className="flex items-center gap-2 text-firmiq-text-secondary/70">
          <span className="w-3 h-0.5 bg-[#8A3324]/30 rounded-full inline-block"></span>
          <span className="text-sm font-medium">not found</span>
        </div>
        <div className={`absolute top-2 right-2 text-firmiq-text-secondary/40 transition-opacity ${isExpanded ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'}`}>
          {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </div>
      </div>
    );
  }

  return (
    <div className={`group relative rounded-md -m-2 p-2 transition-colors ${isExpanded ? 'bg-firmiq-bg' : 'hover:bg-firmiq-bg/60'}`}>
      
      {isEditing ? (
        <div className="flex flex-col gap-2" onClick={e => e.stopPropagation()}>
          <textarea 
            className="w-full text-sm p-2 border border-firmiq-border rounded focus:outline-none focus:border-firmiq-accent/50"
            rows={3}
            value={editValue}
            onChange={e => setEditValue(e.target.value)}
            disabled={isSubmitting}
            autoFocus
          />
          {errorMsg && <div className="text-xs text-red-500 flex items-center gap-1"><AlertCircle className="w-3 h-3"/> {errorMsg}</div>}
          <div className="flex gap-2 justify-end">
            <button 
              className="text-xs text-firmiq-text-secondary px-2 py-1 hover:bg-gray-100 rounded transition-colors"
              onClick={() => { setIsEditing(false); setErrorMsg(null); }}
              disabled={isSubmitting}
            >
              Cancel
            </button>
            <button 
              className="text-xs bg-firmiq-accent text-white px-2 py-1 rounded hover:bg-firmiq-accent/90 transition-colors flex items-center"
              onClick={() => handleReview('incorrect', editValue)}
              disabled={isSubmitting || !editValue.trim()}
            >
              Save Correction
            </button>
          </div>
        </div>
      ) : (
        <div className="flex flex-col gap-1.5" onClick={toggleExpand}>
          <div className="flex items-start justify-between cursor-pointer">
            <div className="text-sm text-firmiq-text-primary font-medium pr-6" title={reviewState === 'corrected' ? `Original: ${originalValue}` : undefined}>
              {displayValue}
            </div>
            
            <div className={`absolute top-2 right-2 text-firmiq-text-secondary/40 transition-opacity ${isExpanded ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'}`}>
              {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </div>
          </div>
          
          <div className="flex items-center gap-2 mt-1" onClick={e => e.stopPropagation()}>
            {/* Status Tag */}
            {reviewState === 'unverified' && (
              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-gray-500 bg-gray-100 px-1.5 py-0.5 rounded">
                <span className="w-1.5 h-1.5 rounded-full bg-gray-400"></span>
                Unverified
              </span>
            )}
            {reviewState === 'verified' && (
              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-green-700 bg-green-50 border border-green-200 px-1.5 py-0.5 rounded">
                <Check className="w-3 h-3" />
                Verified
              </span>
            )}
            {reviewState === 'corrected' && (
              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-amber-700 bg-amber-50 border border-amber-200 px-1.5 py-0.5 rounded" title={`Original: ${originalValue}`}>
                <Edit2 className="w-3 h-3" />
                Corrected
              </span>
            )}
            
            {/* Hover Actions */}
            {reviewState === 'unverified' && (
              <div className="opacity-0 group-hover:opacity-100 transition-opacity flex items-center gap-1 ml-2">
                {!hasLogId ? (
                  <span className="text-[11px] text-gray-400 italic" title="Review unavailable for this result">Unavailable</span>
                ) : (
                  <>
                    <button 
                      className="p-1 rounded text-gray-400 hover:text-green-600 hover:bg-green-50 transition-colors"
                      title="Correct"
                      onClick={(e) => { e.stopPropagation(); handleReview('correct'); }}
                      disabled={isSubmitting}
                    >
                      <Check className="w-3.5 h-3.5" />
                    </button>
                    <button 
                      className="p-1 rounded text-gray-400 hover:text-firmiq-accent hover:bg-firmiq-accent/10 transition-colors"
                      title="Incorrect / Correct it"
                      onClick={(e) => { e.stopPropagation(); setEditValue(displayValue); setIsEditing(true); }}
                      disabled={isSubmitting}
                    >
                      <Edit2 className="w-3.5 h-3.5" />
                    </button>
                  </>
                )}
                {errorMsg && <span className="text-[11px] text-red-500 ml-1 truncate max-w-[80px]" title={errorMsg}>Error</span>}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default function ExtractionTable({ rows, fields }: ExtractionTableProps) {
  const [expandedCell, setExpandedCell] = useState<{ docId: number; field: string } | null>(null);

  const toggleExpand = (docId: number, field: string) => {
    if (expandedCell?.docId === docId && expandedCell?.field === field) {
      setExpandedCell(null);
    } else {
      setExpandedCell({ docId, field });
    }
  };

  return (
    <div className="bg-white border border-firmiq-border rounded-xl shadow-sm overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-[#fcfbf9] border-b border-firmiq-border">
              <th className="py-3 px-5 text-sm font-semibold text-firmiq-text-primary min-w-[200px] border-r border-firmiq-border/40">
                Document
              </th>
              {fields.map((f) => (
                <th key={f} className="py-3 px-5 text-sm font-semibold text-firmiq-text-primary capitalize border-r border-firmiq-border/40 last:border-0 min-w-[220px]">
                  {f}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, idx) => (
              <React.Fragment key={row.document_id}>
                <tr className={`border-b border-firmiq-border hover:bg-[#fcfbf9]/50 transition-colors ${idx === rows.length - 1 && expandedCell?.docId !== row.document_id ? 'border-b-0' : ''}`}>
                  <td className="py-4 px-5 align-top border-r border-firmiq-border/40">
                    <div className="font-medium text-sm text-firmiq-text-primary truncate" title={row.document_title}>
                      {row.document_title}
                    </div>
                  </td>
                  
                  {fields.map((f) => {
                    const cell = row.cells[f];
                    const isExpanded = expandedCell?.docId === row.document_id && expandedCell?.field === f;
                    
                    return (
                      <td key={f} className={`py-4 px-5 align-top border-r border-firmiq-border/40 last:border-0 ${isExpanded ? 'bg-[#fcfbf9] shadow-inner' : ''}`}>
                        <ExtractionCellUI 
                          cell={cell} 
                          isExpanded={isExpanded} 
                          toggleExpand={() => toggleExpand(row.document_id, f)} 
                        />
                      </td>
                    );
                  })}
                </tr>

                {/* Full-width Expanded Reasoning Panel */}
                {expandedCell?.docId === row.document_id && (
                  <tr className="bg-[#fcfbf9]">
                    <td colSpan={fields.length + 1} className="p-0 border-b border-firmiq-border shadow-inner">
                      <div className="p-6 animate-fade-in border-l-4 border-[#8A3324]/80 ml-[200px]">
                        {(() => {
                          const cell = row.cells[expandedCell!.field];
                          const isNotFound = !cell || cell.confidence === 'Insufficient Evidence' || cell.extracted_value === 'Not Found';
                          
                          return (
                            <div className="text-sm">
                              <div className="flex items-center gap-2 text-xs font-semibold text-firmiq-accent mb-3 uppercase tracking-wide">
                                <FileText className="w-4 h-4" />
                                Source Text • {expandedCell!.field}
                              </div>
                              <div className="text-firmiq-text-secondary leading-relaxed font-serif max-w-4xl text-[15px]">
                                {cell?.source_chunk || (isNotFound ? 'No relevant source chunk met the sufficiency threshold.' : 'No source text available.')}
                              </div>
                              {cell?.source_page && (
                                <div className="mt-3 text-[13px] font-medium text-firmiq-text-secondary/70 flex items-center gap-1.5">
                                  <span className="w-1 h-1 rounded-full bg-firmiq-text-secondary/40"></span>
                                  Found on Page {cell.source_page}
                                </div>
                              )}
                            </div>
                          );
                        })()}
                      </div>
                    </td>
                  </tr>
                )}
              </React.Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
