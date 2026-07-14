import { useDocuments } from '../hooks/useDocuments';
import UploadZone from '../components/documents/UploadZone';
import DocumentGrid from '../components/documents/DocumentGrid';
import { PageLoader, ErrorState, EmptyState } from '../components/shared/LoadingStates';
import { FileText } from 'lucide-react';

export default function DocumentsPage() {
  const { documents, loading, error, uploadDocument, deleteDocument, retryDocument, fetchDocuments } =
    useDocuments();

  if (loading && documents.length === 0) {
    return <PageLoader text="Loading documents..." />;
  }

  if (error && documents.length === 0) {
    return <ErrorState message={error} onRetry={fetchDocuments} />;
  }

  return (
    <div className="space-y-8 animate-fade-in pb-12 max-w-[1400px] mx-auto pt-6 px-2">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-firmiq-text-primary font-serif tracking-tight">Document Library</h1>
        <p className="text-sm text-firmiq-text-secondary mt-1">Manage and query your proprietary legal corpus.</p>
      </div>

      {/* Upload Zone */}
      <UploadZone onUpload={uploadDocument} />

      {/* Document Grid */}
      {documents.length > 0 ? (
        <div>
          <div className="flex items-center justify-between mb-6 border-b border-firmiq-border pb-2">
            <h3 className="text-sm font-bold text-firmiq-text-primary font-serif">
              {documents.length} Document{documents.length !== 1 ? 's' : ''} Uploaded
            </h3>
            <div className="flex items-center gap-4 text-[11px] uppercase tracking-widest text-firmiq-text-secondary font-bold bg-white px-4 py-2 rounded-sm border border-[#EBE8E0] shadow-sm">
              <span className="flex items-center gap-1.5"><span className="status-dot-ready shadow-sm" /> {documents.filter((d) => d.status === 'ready').length} Ready</span>
              <span className="w-px h-3 bg-[#EBE8E0]" />
              <span className="flex items-center gap-1.5"><span className="status-dot-processing shadow-sm" /> {documents.filter((d) => d.status === 'processing' || d.status === 'pending').length} Processing</span>
              <span className="w-px h-3 bg-[#EBE8E0]" />
              <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-amber-500 shadow-sm" /> {documents.filter((d) => d.status === 'partial').length} Partial</span>
              <span className="w-px h-3 bg-[#EBE8E0]" />
              <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-red-500 shadow-sm" /> {documents.filter((d) => d.status === 'failed').length} Failed</span>
            </div>
          </div>
          <DocumentGrid documents={documents} onDelete={deleteDocument} onRetry={retryDocument} />
        </div>
      ) : (
        <EmptyState
          icon={FileText}
          title="No documents yet"
          description="Upload PDF documents to start querying your legal corpus with AI-powered search."
        />
      )}
    </div>
  );
}
