import { useCallback, useState } from 'react';
import { Upload, FileText, AlertCircle } from 'lucide-react';

interface UploadZoneProps {
  onUpload: (file: File) => Promise<void>;
}

export default function UploadZone({ onUpload }: UploadZoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const handleFiles = useCallback(
    async (files: FileList | null) => {
      if (!files) return;
      setUploadError(null);

      const pdfFiles = Array.from(files).filter((f) =>
        f.name.toLowerCase().endsWith('.pdf')
      );

      if (pdfFiles.length === 0) {
        setUploadError('Please upload PDF files only');
        return;
      }

      setIsUploading(true);
      try {
        for (const file of pdfFiles) {
          await onUpload(file);
        }
      } catch (err) {
        setUploadError(err instanceof Error ? err.message : 'Upload failed');
      } finally {
        setIsUploading(false);
      }
    },
    [onUpload]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      handleFiles(e.dataTransfer.files);
    },
    [handleFiles]
  );

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      className={`relative border border-dashed rounded-sm p-12 text-center transition-all duration-300 cursor-pointer bg-white shadow-[0_4px_20px_-4px_rgba(0,0,0,0.05)] ${
        isDragging
          ? 'border-firmiq-accent bg-firmiq-accent/5 scale-[1.01] shadow-[0_8px_30px_-4px_rgba(127,29,29,0.08)]'
          : 'border-firmiq-accent/40 hover:border-firmiq-accent/80 hover:shadow-[0_8px_30px_-4px_rgba(127,29,29,0.08)]'
      }`}
    >
      <input
        type="file"
        accept=".pdf"
        multiple
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        onChange={(e) => handleFiles(e.target.files)}
        disabled={isUploading}
      />

      <div className="flex flex-col items-center gap-3">
        {isUploading ? (
          <>
            <div className="w-10 h-10 border-2 border-firmiq-border rounded-full animate-spin border-t-firmiq-accent" />
            <p className="text-sm text-firmiq-text-secondary">Uploading...</p>
          </>
        ) : (
          <>
            <div className="w-12 h-12 bg-firmiq-accent/10 rounded flex items-center justify-center border border-firmiq-accent/20">
              {isDragging ? (
                <FileText className="w-6 h-6 text-firmiq-accent" />
              ) : (
                <Upload className="w-6 h-6 text-firmiq-accent" />
              )}
            </div>
            <div>
              <p className="text-sm font-medium text-firmiq-text-primary">
                {isDragging ? 'Drop PDFs here' : 'Drag & drop PDFs or click to browse'}
              </p>
              <p className="text-xs text-firmiq-muted mt-1">
                Supports multiple PDF files up to 50MB each
              </p>
            </div>
          </>
        )}

        {uploadError && (
          <div className="flex items-center gap-2 text-firmiq-danger text-xs mt-2">
            <AlertCircle className="w-3.5 h-3.5" />
            {uploadError}
          </div>
        )}
      </div>
    </div>
  );
}
