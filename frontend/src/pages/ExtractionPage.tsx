import { useState, useEffect } from 'react';
import { Table, Search, AlertCircle, FileText, Download } from 'lucide-react';
import ExtractionTable from '../components/ExtractionTable';

const DEFAULT_FIELDS = [
  'termination notice period',
  'governing law',
  'indemnification cap',
  'probation period',
];

export default function ExtractionPage() {
  const [documents, setDocuments] = useState<any[]>([]);
  const [selectedDocs, setSelectedDocs] = useState<number[]>([]);
  const [fields, setFields] = useState<string[]>(DEFAULT_FIELDS);
  const [newField, setNewField] = useState('');
  
  const [isExtracting, setIsExtracting] = useState(false);
  const [results, setResults] = useState<any[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/documents/')
      .then((res) => res.json())
      .then((data) => {
        // filter out documents that might be just processing
        setDocuments(data.filter((d: any) => d.status === 'ready' || !d.status));
      })
      .catch((err) => console.error('Failed to fetch documents', err));
  }, []);

  const handleExtract = async () => {
    if (selectedDocs.length === 0 || fields.length === 0) return;
    
    setIsExtracting(true);
    setError(null);
    setResults(null);
    
    try {
      const response = await fetch('/api/extract-table', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          document_ids: selectedDocs,
          fields: fields,
        }),
      });
      
      if (!response.ok) {
        throw new Error('Extraction failed on server');
      }
      
      const data = await response.json();
      setResults(data.rows);
    } catch (err: any) {
      setError(err.message || 'An error occurred during extraction');
    } finally {
      setIsExtracting(false);
    }
  };

  const toggleDoc = (id: number) => {
    setSelectedDocs((prev) =>
      prev.includes(id) ? prev.filter((d) => d !== id) : [...prev, id]
    );
  };

  const addField = () => {
    if (newField.trim() && !fields.includes(newField.trim())) {
      setFields([...fields, newField.trim()]);
      setNewField('');
    }
  };
  
  const removeField = (f: string) => {
    setFields(fields.filter(x => x !== f));
  };

  return (
    <div className="h-full flex flex-col pt-8 pb-12 max-w-7xl mx-auto px-6">
      <div className="mb-8 animate-fade-in">
        <h1 className="text-[32px] font-bold text-firmiq-text-primary tracking-tight mb-2 font-serif flex items-center gap-3">
          <Table className="w-8 h-8 text-firmiq-accent" />
          Tabular Extraction
        </h1>
        <p className="text-firmiq-text-secondary text-[15px]">
          Extract specific clauses across multiple documents simultaneously. The hallucination firewall automatically rejects fields with insufficient evidence.
        </p>
      </div>

      <div className="grid grid-cols-12 gap-8 mb-8 animate-fade-in-up">
        {/* Documents Selection */}
        <div className="col-span-12 lg:col-span-5 bg-white border border-firmiq-border rounded-xl p-5 shadow-sm">
          <h2 className="text-[15px] font-semibold text-firmiq-text-primary mb-4 flex items-center gap-2">
            <FileText className="w-4 h-4 text-firmiq-text-secondary" />
            Select Documents
          </h2>
          <div className="max-h-[200px] overflow-y-auto space-y-2 pr-2 custom-scrollbar">
            {documents.length === 0 ? (
              <p className="text-sm text-firmiq-text-secondary">No documents available.</p>
            ) : (
              documents.map((doc) => (
                <label key={doc.id} className="flex items-start gap-3 p-3 border border-firmiq-border/60 rounded-lg hover:bg-firmiq-bg/50 cursor-pointer transition-colors">
                  <input
                    type="checkbox"
                    checked={selectedDocs.includes(doc.id)}
                    onChange={() => toggleDoc(doc.id)}
                    className="mt-1 w-4 h-4 text-firmiq-accent border-gray-300 rounded focus:ring-firmiq-accent/20"
                  />
                  <div>
                    <div className="text-sm font-medium text-firmiq-text-primary line-clamp-1" title={doc.original_filename}>
                      {doc.original_filename}
                    </div>
                    {doc.doc_type && <div className="text-xs text-firmiq-text-secondary mt-0.5">{doc.doc_type}</div>}
                  </div>
                </label>
              ))
            )}
          </div>
        </div>

        {/* Fields Selection */}
        <div className="col-span-12 lg:col-span-7 bg-white border border-firmiq-border rounded-xl p-5 shadow-sm">
          <h2 className="text-[15px] font-semibold text-firmiq-text-primary mb-4 flex items-center gap-2">
            <Search className="w-4 h-4 text-firmiq-text-secondary" />
            Target Fields
          </h2>
          
          <div className="flex flex-wrap gap-2 mb-4">
            {fields.map(f => (
              <span key={f} className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-firmiq-bg border border-firmiq-border rounded-md text-sm text-firmiq-text-primary">
                {f}
                <button onClick={() => removeField(f)} className="text-firmiq-text-secondary hover:text-red-500 ml-1">&times;</button>
              </span>
            ))}
          </div>
          
          <div className="flex gap-2">
            <input 
              type="text" 
              value={newField}
              onChange={(e) => setNewField(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && addField()}
              placeholder="e.g. governing law, notice period..." 
              className="flex-1 text-sm bg-white border border-firmiq-border rounded-lg px-4 py-2 focus:outline-none focus:border-firmiq-accent/50 focus:ring-1 focus:ring-firmiq-accent/50 transition-all placeholder:text-firmiq-text-secondary/60"
            />
            <button 
              onClick={addField}
              disabled={!newField.trim()}
              className="px-4 py-2 bg-firmiq-bg border border-firmiq-border text-firmiq-text-primary text-sm font-medium rounded-lg hover:bg-gray-100 disabled:opacity-50 transition-colors"
            >
              Add Field
            </button>
          </div>
        </div>
      </div>
      
      {/* Action Bar */}
      <div className="flex justify-end mb-8 animate-fade-in-up" style={{ animationDelay: '100ms' }}>
        <button 
          onClick={handleExtract}
          disabled={selectedDocs.length === 0 || fields.length === 0 || isExtracting}
          className="px-6 py-2.5 bg-firmiq-accent text-white text-[15px] font-medium rounded-lg hover:bg-firmiq-accent/90 disabled:opacity-50 disabled:cursor-not-allowed shadow-sm transition-all"
        >
          {isExtracting ? (
            <span className="flex items-center gap-2">
              <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Extracting...
            </span>
          ) : 'Run Extraction'}
        </button>
      </div>
      
      {error && (
        <div className="mb-8 p-4 bg-red-50 border border-red-100 text-red-600 rounded-lg text-sm flex items-start gap-3">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          {error}
        </div>
      )}

      {/* Results */}
      {results && (
        <div className="animate-fade-in-up" style={{ animationDelay: '200ms' }}>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-serif font-bold text-firmiq-text-primary">Extraction Results</h2>
            <button className="flex items-center gap-2 px-3 py-1.5 text-sm text-firmiq-text-secondary bg-white border border-firmiq-border rounded hover:text-firmiq-text-primary transition-colors">
              <Download className="w-4 h-4" />
              Export CSV
            </button>
          </div>
          <ExtractionTable rows={results} fields={fields} />
        </div>
      )}
    </div>
  );
}
