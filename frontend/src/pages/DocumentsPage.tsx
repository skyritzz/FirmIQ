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
    <div className="space-y-6 animate-fade-in">
      {/* Upload Zone */}
      <UploadZone onUpload={uploadDocument} />

      {/* Document Grid */}
      {documents.length > 0 ? (
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-firmiq-text-secondary">
              {documents.length} Document{documents.length !== 1 ? 's' : ''}
            </h3>
            <div className="flex items-center gap-2 text-xs text-firmiq-muted">
              <span className="status-dot-ready" /> {documents.filter((d) => d.status === 'ready').length} Ready
              <span className="status-dot-processing ml-2" /> {documents.filter((d) => d.status === 'processing' || d.status === 'pending').length} Processing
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
