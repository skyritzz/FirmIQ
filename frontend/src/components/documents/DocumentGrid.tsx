import { useState } from 'react';
import {
  FileText,
  Scale,
  Gavel,
  BookOpen,
  ShieldCheck,
  File,
  Trash2,
  Eye,
  X,
  RotateCcw,
} from 'lucide-react';
import type { Document } from '../../hooks/useDocuments';
import StatusBadge from './StatusBadge';
import { formatBytes, formatDate, truncate } from '../../lib/utils';

interface DocumentGridProps {
  documents: Document[];
  onDelete: (id: number) => void;
  onRetry: (id: number) => void;
}

const docTypeIcons: Record<string, React.ElementType> = {
  contract: Scale,
  judgment: Gavel,
  brief: BookOpen,
  compliance: ShieldCheck,
  other: File,
};

export default function DocumentGrid({ documents, onDelete, onRetry }: DocumentGridProps) {
  const [selectedDoc, setSelectedDoc] = useState<Document | null>(null);

  return (
    <>
      <div className="glass-card overflow-hidden bg-white shadow-sm border border-firmiq-border rounded-2xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse whitespace-nowrap">
            <thead>
              <tr className="bg-[#FDFBF7] border-b border-firmiq-border/80">
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif min-w-[350px]">Filename</th>
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif">Upload Date</th>
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif">Status</th>
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif">Type</th>
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif text-right">Pages</th>
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif text-right">Chunks</th>
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif text-right">Size</th>
                <th className="py-3 px-4 text-xs font-bold text-firmiq-text-primary uppercase tracking-wider font-serif text-right min-w-[120px]">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-firmiq-border/50">
              {documents.map((doc) => {
                const Icon = docTypeIcons[doc.doc_type] || File;
                return (
                  <tr 
                    key={doc.id} 
                    className="hover:bg-[#FDFBF7]/50 transition-colors duration-150 group"
                  >
                    <td className="py-2.5 px-4">
                      <div className="flex items-center gap-3">
                        <div className="p-1.5 bg-firmiq-accent/5 rounded-lg border border-firmiq-accent/10 text-firmiq-accent group-hover:bg-firmiq-accent/10 transition-colors">
                          <Icon className="w-4 h-4" />
                        </div>
                        <span className="text-[13px] font-semibold text-firmiq-text-primary truncate max-w-[350px] md:max-w-[450px]" title={doc.original_filename}>
                          {doc.original_filename}
                        </span>
                      </div>
                    </td>
                    <td className="py-2.5 px-4 text-[13px] text-firmiq-text-secondary font-medium">
                      {formatDate(doc.upload_time)}
                    </td>
                    <td className="py-2.5 px-4">
                      <StatusBadge status={doc.status} />
                    </td>
                    <td className="py-2.5 px-4">
                      <span className="badge-info capitalize shadow-sm bg-white">{doc.doc_type}</span>
                    </td>
                    <td className="py-2.5 px-4 text-[13px] text-firmiq-text-secondary font-mono text-right">
                      {doc.page_count}
                    </td>
                    <td className="py-2.5 px-4 text-[13px] text-firmiq-text-secondary font-mono text-right">
                      {doc.chunk_count}
                    </td>
                    <td className="py-2.5 px-4 text-[13px] text-firmiq-text-secondary font-mono text-right">
                      {formatBytes(doc.file_size)}
                    </td>
                    <td className="py-2.5 px-4 text-right">
                      <div className="flex items-center justify-end gap-1.5 opacity-0 group-hover:opacity-100 transition-opacity">
                        <button
                          onClick={() => setSelectedDoc(doc)}
                          className="p-1.5 rounded-md hover:bg-black/5 text-firmiq-muted hover:text-firmiq-text-primary transition-colors border border-transparent hover:border-black/10"
                          title="View details"
                        >
                          <Eye className="w-4 h-4" />
                        </button>
                        {doc.status === 'failed' && (
                          <button
                            onClick={() => onRetry(doc.id)}
                            className="p-1.5 rounded-md hover:bg-firmiq-accent/10 text-firmiq-muted hover:text-firmiq-accent transition-colors border border-transparent hover:border-firmiq-accent/20"
                            title="Retry"
                          >
                            <RotateCcw className="w-4 h-4" />
                          </button>
                        )}
                        <button
                          onClick={() => {
                            if (confirm(`Delete "${doc.original_filename}"?`)) {
                              onDelete(doc.id);
                            }
                          }}
                          className="p-1.5 rounded-md hover:bg-red-50 text-firmiq-muted hover:text-red-600 transition-colors border border-transparent hover:border-red-200"
                          title="Delete"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          {documents.length === 0 && (
            <div className="py-12 text-center text-sm text-firmiq-muted">
              No documents found.
            </div>
          )}
        </div>
      </div>

      {/* Detail Drawer */}
      {selectedDoc && (
        <div className="fixed inset-0 z-50 flex justify-end">
          <div
            className="absolute inset-0 bg-black/20 backdrop-blur-sm transition-opacity"
            onClick={() => setSelectedDoc(null)}
          />
          <div className="relative w-[440px] bg-[#FDFBF7] border-l border-firmiq-border h-full overflow-y-auto animate-slide-in shadow-2xl">
            <div className="p-8">
              <div className="flex items-center justify-between mb-8 border-b border-firmiq-border pb-4">
                <h3 className="text-xl font-bold text-firmiq-text-primary font-serif">
                  Document Details
                </h3>
                <button
                  onClick={() => setSelectedDoc(null)}
                  className="p-2 rounded-full hover:bg-black/5 transition-colors"
                >
                  <X className="w-5 h-5 text-firmiq-muted hover:text-firmiq-text-primary" />
                </button>
              </div>

              <div className="space-y-6">
                <div className="glass-card bg-white p-5 space-y-4">
                  <div className="flex items-start gap-3">
                    <div className="p-2.5 bg-firmiq-accent/10 rounded-lg text-firmiq-accent mt-0.5 border border-firmiq-accent/20">
                       <FileText className="w-6 h-6" />
                    </div>
                    <div>
                      <span className="font-bold text-firmiq-text-primary text-base leading-tight block mb-2">{selectedDoc.original_filename}</span>
                      <StatusBadge status={selectedDoc.status} />
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  {[
                    { label: 'Type', value: selectedDoc.doc_type },
                    { label: 'Pages', value: selectedDoc.page_count },
                    { label: 'Chunks', value: selectedDoc.chunk_count },
                    { label: 'Size', value: formatBytes(selectedDoc.file_size) },
                    { label: 'Uploaded', value: formatDate(selectedDoc.upload_time) },
                    {
                      label: 'Processed',
                      value: selectedDoc.processed_time
                        ? formatDate(selectedDoc.processed_time)
                        : 'N/A',
                    },
                  ].map((item) => (
                    <div key={item.label} className="glass-card bg-white p-4">
                      <p className="text-[11px] font-bold text-firmiq-muted uppercase tracking-wider mb-1">{item.label}</p>
                      <p className="text-sm font-semibold text-firmiq-text-primary capitalize">{item.value}</p>
                    </div>
                  ))}
                </div>

                {selectedDoc.title && (
                  <div className="glass-card bg-white p-5">
                    <p className="text-[11px] font-bold text-firmiq-muted uppercase tracking-wider mb-2">Title</p>
                    <p className="text-sm font-medium text-firmiq-text-primary">{selectedDoc.title}</p>
                  </div>
                )}

                {selectedDoc.extracted_text_preview && (
                  <div className="glass-card bg-white p-5">
                    <p className="text-[11px] font-bold text-firmiq-muted uppercase tracking-wider mb-3">Text Preview</p>
                    <p className="text-sm text-firmiq-text-secondary leading-relaxed whitespace-pre-wrap font-serif">
                      {truncate(selectedDoc.extracted_text_preview, 500)}
                    </p>
                  </div>
                )}

                {selectedDoc.error_message && (
                  <div className="bg-red-50 border border-red-200 rounded-xl p-5 shadow-sm">
                    <p className="text-[11px] text-red-600 font-bold uppercase tracking-wider mb-2">Error Details</p>
                    <p className="text-sm text-red-800 font-medium">
                      {selectedDoc.error_message}
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
