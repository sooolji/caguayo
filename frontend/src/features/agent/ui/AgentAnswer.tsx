import { useState } from 'react';
import { Copy } from 'lucide-react';

// Renderizar texto como nodos React: nunca interpretar HTML ni ejecutar código.
export function splitAnswer(answer: string) {
  return answer.split(/(```[\s\S]*?```)/g).filter(Boolean).map(part => {
    if (!part.startsWith('```') || !part.endsWith('```') || part.length < 6) return { kind: 'text' as const, text: part };
    const body = part.slice(3, -3);
    const header = /^([a-zA-Z][\w+#.-]*)(?:[ \t]*\r?\n|[ \t]+)/.exec(body);
    return { kind: 'code' as const, language: header?.[1] ?? '', text: (header ? body.slice(header[0].length) : body).replace(/^\r?\n|\r?\n$/g, '') };
  });
}

function Code({ text, language }: { text: string; language: string }) {
  const [feedback, setFeedback] = useState('');
  async function copy() {
    try { await navigator.clipboard.writeText(text); setFeedback('Copiado'); }
    catch { setFeedback('No se pudo copiar'); }
  }
  return <div className="min-w-0 overflow-hidden rounded-xl border border-gray-200 bg-gray-50">
    <div className="flex items-center justify-between gap-2 border-b border-gray-200 px-3 py-2 text-xs text-gray-600">
      <span>{language || 'Código'}</span>
      <button type="button" aria-label="Copiar código" onClick={() => void copy()} className="flex items-center gap-1 rounded px-2 py-1 hover:bg-gray-200 focus-visible:outline-brand-500"><Copy size={14} /> Copiar</button>
    </div>
    <pre className="overflow-x-auto p-3 text-xs leading-relaxed"><code>{text}</code></pre>
    {feedback && <p role="status" className="px-3 pb-2 text-xs">{feedback}</p>}
  </div>;
}

export function AgentAnswer({ answer }: { answer: string }) {
  return <div className="min-w-0 space-y-3">{splitAnswer(answer).map((part, index) =>
    part.kind === 'code' ? <Code key={index} text={part.text} language={part.language} />
      : <p key={index} className="whitespace-pre-wrap break-words">{part.text.trim()}</p>
  )}</div>;
}
