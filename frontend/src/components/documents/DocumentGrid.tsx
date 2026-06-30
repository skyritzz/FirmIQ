import { useMemo, useState } from 'react';
import { AgGridReact } from 'ag-grid-react';
import { type ColDef, type ICellRendererParams } from 'ag-grid-community';
import 'ag-grid-community/styles/ag-grid.css';
import 'ag-grid-community/styles/ag-theme-alpine.css';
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

  const columnDefs = useMemo<ColDef[]>(
    () => [
      {
        headerName: 'Filename',
        field: 'original_filename',
        flex: 2,
        minWidth: 200,
        cellRenderer: (params: ICellRendererParams) => {
          const doc = params.data as Document;
          const Icon = docTypeIcons[doc.doc_type] || File;
          return (
            <div className="flex items-center gap-2 py-1">
              <Icon className="w-4 h-4 text-firmiq-accent flex-shrink-0" />
              <span className="truncate">{doc.original_filename}</span>
            </div>
          );
        },
      },
      {
        headerName: 'Upload Date',
        field: 'upload_time',
        flex: 1,
        minWidth: 140,
        valueFormatter: (params) => formatDate(params.value),
      },
      {
        headerName: 'Status',
        field: 'status',
        width: 130,
        cellRenderer: (params: ICellRendererParams) => (
          <StatusBadge status={params.value} />
        ),
      },
      {
        headerName: 'Type',
        field: 'doc_type',
        width: 140,
        cellRenderer: (params: ICellRendererParams) => (
          <span className="badge-info capitalize">{params.value}</span>
        ),
      },
      {
        headerName: 'Pages',
        field: 'page_count',
        width: 80,
        type: 'numericColumn',
      },
      {
        headerName: 'Chunks',
        field: 'chunk_count',
        width: 90,
        type: 'numericColumn',
      },
      {
        headerName: 'Size',
        field: 'file_size',
        width: 110,
        valueFormatter: (params) => formatBytes(params.value),
      },
      {
        headerName: 'Actions',
        width: 100,
        cellRenderer: (params: ICellRendererParams) => {
          const doc = params.data as Document;
          return (
            <div className="flex items-center gap-1 py-1">
              <button
                onClick={() => setSelectedDoc(doc)}
                className="p-1.5 rounded hover:bg-white/10 text-firmiq-muted hover:text-firmiq-text-primary transition-colors"
                title="View details"
              >
                <Eye className="w-3.5 h-3.5" />
              </button>
              {doc.status === 'failed' && (
                <button
                  onClick={() => onRetry(doc.id)}
                  className="p-1.5 rounded hover:bg-firmiq-accent/10 text-firmiq-muted hover:text-firmiq-accent transition-colors"
                  title="Retry"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                </button>
              )}
              <button
                onClick={() => {
                  if (confirm(`Delete "${doc.original_filename}"?`)) {
                    onDelete(doc.id);
                  }
                }}
                className="p-1.5 rounded hover:bg-firmiq-danger/10 text-firmiq-muted hover:text-firmiq-danger transition-colors"
                title="Delete"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          );
        },
      },
    ],
    [onDelete, onRetry]
  );

  return (
    <>
      <div className="ag-theme-alpine-dark w-full h-[500px] rounded overflow-hidden border border-firmiq-border">
        <AgGridReact
          rowData={documents}
          columnDefs={columnDefs}
          defaultColDef={{
            resizable: true,
            sortable: true,
          }}
          animateRows={true}
          rowSelection="multiple"
          getRowId={(params) => String(params.data.id)}
          domLayout="normal"
        />
      </div>

      {/* Detail Drawer */}
      {selectedDoc && (
        <div className="fixed inset-0 z-50 flex justify-end">
          <div
            className="absolute inset-0 bg-black/50 backdrop-blur-sm"
            onClick={() => setSelectedDoc(null)}
          />
          <div className="relative w-[440px] bg-firmiq-sidebar border-l border-firmiq-border h-full overflow-y-auto animate-slide-in">
            <div className="p-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-firmiq-text-primary">
                  Document Details
                </h3>
                <button
                  onClick={() => setSelectedDoc(null)}
                  className="p-1.5 rounded hover:bg-white/10 transition-colors"
                >
                  <X className="w-5 h-5 text-firmiq-muted" />
                </button>
              </div>

              <div className="space-y-4">
                <div className="glass-card p-4 space-y-3">
                  <div className="flex items-center gap-2">
                    <FileText className="w-5 h-5 text-firmiq-accent" />
                    <span className="font-medium">{selectedDoc.original_filename}</span>
                  </div>
                  <StatusBadge status={selectedDoc.status} />
                </div>

                <div className="grid grid-cols-2 gap-3">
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
                    <div key={item.label} className="glass-card p-3">
                      <p className="text-xs text-firmiq-muted">{item.label}</p>
                      <p className="text-sm font-medium capitalize mt-0.5">{item.value}</p>
                    </div>
                  ))}
                </div>

                {selectedDoc.title && (
                  <div className="glass-card p-4">
                    <p className="text-xs text-firmiq-muted mb-1">Title</p>
                    <p className="text-sm">{selectedDoc.title}</p>
                  </div>
                )}

                {selectedDoc.extracted_text_preview && (
                  <div className="glass-card p-4">
                    <p className="text-xs text-firmiq-muted mb-2">Text Preview</p>
                    <p className="text-xs text-firmiq-text-secondary leading-relaxed whitespace-pre-wrap">
                      {truncate(selectedDoc.extracted_text_preview, 500)}
                    </p>
                  </div>
                )}

                {selectedDoc.error_message && (
                  <div className="bg-firmiq-danger/10 border border-firmiq-danger/20 rounded p-4">
                    <p className="text-xs text-firmiq-danger font-medium mb-1">Error</p>
                    <p className="text-xs text-firmiq-text-secondary">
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
