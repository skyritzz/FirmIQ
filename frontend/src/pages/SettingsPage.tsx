import { useState } from 'react';
import { Save, Server, Brain, Database, Key, RefreshCw } from 'lucide-react';

export default function SettingsPage() {
  const [settings, setSettings] = useState({
    ollamaUrl: 'http://localhost:11434',
    ollamaModel: 'llama3.1:8b',
    qdrantUrl: 'http://localhost:6333',
    embeddingModel: 'BAAI/bge-m3',
    chunkSize: 512,
    chunkOverlap: 50,
    maxUploadMb: 50,
  });

  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const settingSections = [
    {
      title: 'LLM Configuration',
      icon: Brain,
      fields: [
        { key: 'ollamaUrl', label: 'Ollama URL', type: 'text' },
        { key: 'ollamaModel', label: 'Model', type: 'text' },
      ],
    },
    {
      title: 'Vector Database',
      icon: Database,
      fields: [
        { key: 'qdrantUrl', label: 'Qdrant URL', type: 'text' },
        { key: 'embeddingModel', label: 'Embedding Model', type: 'text' },
      ],
    },
    {
      title: 'Document Processing',
      icon: Server,
      fields: [
        { key: 'chunkSize', label: 'Chunk Size (tokens)', type: 'number' },
        { key: 'chunkOverlap', label: 'Chunk Overlap (tokens)', type: 'number' },
        { key: 'maxUploadMb', label: 'Max Upload Size (MB)', type: 'number' },
      ],
    },
  ];

  return (
    <div className="max-w-2xl mx-auto space-y-6 animate-fade-in">
      {settingSections.map((section) => (
        <div key={section.title} className="glass-card p-6">
          <div className="flex items-center gap-3 mb-5">
            <div className="w-8 h-8 bg-firmiq-accent/10 rounded flex items-center justify-center">
              <section.icon className="w-4 h-4 text-firmiq-accent" />
            </div>
            <h3 className="text-sm font-semibold text-firmiq-text-primary">
              {section.title}
            </h3>
          </div>

          <div className="space-y-4">
            {section.fields.map((field) => (
              <div key={field.key}>
                <label className="block text-xs text-firmiq-muted mb-1.5">
                  {field.label}
                </label>
                <input
                  type={field.type}
                  value={settings[field.key as keyof typeof settings]}
                  onChange={(e) =>
                    setSettings((s) => ({
                      ...s,
                      [field.key]:
                        field.type === 'number'
                          ? parseInt(e.target.value) || 0
                          : e.target.value,
                    }))
                  }
                  className="input-dark w-full text-sm"
                />
              </div>
            ))}
          </div>
        </div>
      ))}

      {/* Save Button */}
      <div className="flex justify-end">
        <button
          onClick={handleSave}
          className={`btn-primary flex items-center gap-2 ${
            saved ? 'bg-firmiq-success hover:bg-firmiq-success' : ''
          }`}
        >
          {saved ? (
            <>
              <RefreshCw className="w-4 h-4" />
              Saved!
            </>
          ) : (
            <>
              <Save className="w-4 h-4" />
              Save Settings
            </>
          )}
        </button>
      </div>
    </div>
  );
}
