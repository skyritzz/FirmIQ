import { useState, useEffect, useCallback } from 'react';
import api from '../lib/api';

export interface Document {
  id: number;
  filename: string;
  original_filename: string;
  file_size: number;
  page_count: number;
  chunk_count: number;
  status: string;
  doc_type: string;
  title: string | null;
  upload_time: string;
  processed_time: string | null;
  error_message: string | null;
  extracted_text_preview: string | null;
}

export function useDocuments() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDocuments = useCallback(async () => {
    try {
      setLoading(true);
      const { data } = await api.get('/documents/');
      setDocuments(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch documents');
    } finally {
      setLoading(false);
    }
  }, []);

  const uploadDocument = useCallback(async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);

    try {
      const { data } = await api.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      await fetchDocuments();
      return data;
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      const msg = typeof detail === 'string' ? detail : err instanceof Error ? err.message : 'Upload failed';
      throw new Error(msg);
    }
  }, [fetchDocuments]);

  const deleteDocument = useCallback(async (id: number) => {
    try {
      await api.delete(`/documents/${id}`);
      await fetchDocuments();
    } catch (err) {
      throw err instanceof Error ? err : new Error('Delete failed');
    }
  }, [fetchDocuments]);

  const retryDocument = useCallback(async (id: number) => {
    try {
      await api.post(`/documents/${id}/retry`);
      await fetchDocuments();
    } catch (err) {
      throw err instanceof Error ? err : new Error('Retry failed');
    }
  }, [fetchDocuments]);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  // Poll for processing documents
  useEffect(() => {
    const hasProcessing = documents.some(
      (d) => d.status === 'processing' || d.status === 'pending'
    );
    if (!hasProcessing) return;

    const interval = setInterval(fetchDocuments, 3000);
    return () => clearInterval(interval);
  }, [documents, fetchDocuments]);

  return {
    documents,
    loading,
    error,
    fetchDocuments,
    uploadDocument,
    deleteDocument,
    retryDocument,
  };
}
