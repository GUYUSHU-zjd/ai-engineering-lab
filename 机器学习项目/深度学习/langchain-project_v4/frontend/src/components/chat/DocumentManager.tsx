import { useState, useEffect, useRef } from 'react';

interface DocStatus {
  indexed: boolean;
  files: Record<string, { chunks: number; ingested_at: string }>;
  total_chunks: number;
}

export function DocumentManager() {
  const [status, setStatus] = useState<DocStatus>({ indexed: false, files: {}, total_chunks: 0 });
  const [uploading, setUploading] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const fetchStatus = async () => {
    try {
      const res = await fetch('/api/v1/documents/status');
      const data = await res.json();
      setStatus(data);
    } catch { /* backend not ready */ }
  };

  useEffect(() => { fetchStatus(); }, []);

  const upload = async (file: File) => {
    setUploading(true);
    try {
      const form = new FormData();
      form.append('file', file);
      const res = await fetch('/api/v1/documents/upload', { method: 'POST', body: form });
      const data = await res.json();
      if (res.ok) {
        await fetchStatus();
        if (!expanded) setExpanded(true);
      } else {
        alert(data.detail || '上传失败');
      }
    } catch {
      alert('上传失败，请检查后端服务');
    }
    setUploading(false);
  };

  const clearAll = async () => {
    if (!confirm('确定要清除所有已索引的文档吗？')) return;
    await fetch('/api/v1/documents/clear', { method: 'DELETE' });
    await fetchStatus();
  };

  return (
    <div className="mt-4 pt-3 border-t border-slate-200/60 dark:border-white/5">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center justify-between w-full text-xs font-semibold text-slate-400 dark:text-slate-500
                   uppercase tracking-wider hover:text-slate-600 dark:hover:text-slate-300 transition-colors"
      >
        <span>📄 知识库 {status.total_chunks > 0 && `(${status.total_chunks} 片段)`}</span>
        <span className="text-[0.6rem] transition-transform" style={{ transform: expanded ? 'rotate(90deg)' : '' }}>▶</span>
      </button>

      {expanded && (
        <div className="mt-2 space-y-2 animate-fade-in">
          {/* 文件列表 */}
          {Object.keys(status.files).length > 0 ? (
            <div className="space-y-1">
              {Object.entries(status.files).map(([name, info]) => (
                <div key={name} className="flex items-center justify-between text-xs px-2 py-1.5 rounded-lg
                                              bg-white/40 dark:bg-white/5">
                  <span className="truncate flex-1 text-slate-600 dark:text-slate-300">{name}</span>
                  <span className="text-slate-400 shrink-0 ml-2">{info.chunks} 片段</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-400 px-2">暂无文档，上传 PDF/TXT/MD 文件</p>
          )}

          {/* 操作按钮 */}
          <div className="flex gap-1.5">
            <button
              onClick={() => fileRef.current?.click()}
              disabled={uploading}
              className="flex-1 px-2.5 py-1.5 text-xs rounded-lg gradient-brand text-white
                         hover:shadow-md hover:shadow-primary-500/20 transition-all disabled:opacity-50"
            >
              {uploading ? '上传中...' : '📤 上传文档'}
            </button>
            {status.total_chunks > 0 && (
              <button
                onClick={clearAll}
                className="px-2.5 py-1.5 text-xs rounded-lg glass text-red-500 hover:bg-red-50 dark:hover:bg-red-500/10 transition-all"
              >
                ✕
              </button>
            )}
          </div>
          <input
            ref={fileRef}
            type="file"
            accept=".pdf,.txt,.md"
            className="hidden"
            onChange={e => { const f = e.target.files?.[0]; if (f) upload(f); e.target.value = ''; }}
          />
        </div>
      )}
    </div>
  );
}
