import type { AgentApi, AgentJob, Conversation, GroundedAnswer } from '../domain/agent';
import { AgentApiError } from './agent-api';

const example: GroundedAnswer = {
  status: 'answered',
  reason: null,
  answer: 'Ejemplo ficticio: hay 17 clientes activos en el conjunto de datos de demostración.',
  citations: [{
    label: 'E1',
    evidence: {
      reference: 'demo:clientes-activos',
      tool: 'contar_clientes',
      source_tables: ['clientes (simulada)'],
      filters: { estado: 'ACTIVO' },
      facts: { cantidad: 17 },
    },
  }],
  partial_evidence: false,
  metrics: { total_ms: 5000 },
};

// Adaptador en memoria. No recibe token, no usa fetch, almacenamiento ni datos ERP.
// Cada instancia se descarta al salir de la sesión. Los tiempos son simulados.
export function createAgentDemoApi(now: () => number = Date.now): AgentApi {
  const timestamp = () => new Date(now()).toISOString();
  const conversations: Conversation[] = [{ id: 'demo-1', title: 'Consultas de ejemplo', created_at: timestamp() }];
  const histories = new Map<string, AgentJob[]>([['demo-1', [{
    id: 'demo-initial',
    question: '¿Cuántos clientes activos tenemos?',
    state: 'completed',
    created_at: timestamp(),
    finished_at: timestamp(),
    error_code: null,
    restricted: false,
    result: example,
  }]]]);
  const submitted = new Map<string, number>();
  function ensure(signal: AbortSignal) {
    if (signal.aborted) throw new DOMException('Solicitud cancelada', 'AbortError');
  }
  function jobs(id: string): AgentJob[] {
    const value = histories.get(id);
    if (!value) throw new AgentApiError(404);
    return value;
  }
  function current(job: AgentJob): AgentJob {
    const start = submitted.get(job.id);
    if (start === undefined) return job;
    const elapsed = now() - start;
    if (elapsed < 2000) return { ...job, state: 'pending' };
    if (elapsed < 5000) return { ...job, state: 'running' };
    return {
      ...job,
      state: 'completed',
      finished_at: new Date(start + 5000).toISOString(),
      result: {
        status: 'abstained', reason: 'no_evidence',
        answer: 'Esta es una respuesta de demostración. No se ejecutó ningún modelo ni se consultaron datos empresariales.',
        citations: [], partial_evidence: false, metrics: { total_ms: 5000 },
      },
    };
  }
  return {
    async status(signal) { ensure(signal); return { enabled: true }; },
    async conversations(signal) { ensure(signal); return [...conversations]; },
    async create(title, signal) {
      ensure(signal);
      const item = { id: crypto.randomUUID(), title: title ?? 'Nueva conversación', created_at: timestamp() };
      conversations.unshift(item);
      histories.set(item.id, []);
      return item;
    },
    async rename(id, title, signal) {
      ensure(signal);
      const index = conversations.findIndex(item => item.id === id);
      if (index < 0) throw new AgentApiError(404);
      conversations[index] = { ...conversations[index], title };
      return conversations[index];
    },
    async delete(id, signal) {
      ensure(signal);
      const list = jobs(id);
      if (list.some(job => ['pending', 'running'].includes(current(job).state))) throw new AgentApiError(429);
      const index = conversations.findIndex(item => item.id === id);
      for (const job of list) submitted.delete(job.id);
      histories.delete(id);
      conversations.splice(index, 1);
      return { deleted: true };
    },
    async history(id, signal) {
      ensure(signal);
      return jobs(id).map(current);
    },
    async enqueue(id, jobId, question, signal) {
      ensure(signal);
      const list = jobs(id);
      const existing = list.find(job => job.id === jobId);
      if (existing) return { id: jobId, state: current(existing).state };
      if (Array.from(histories.values()).some(items => items.some(job => {
        const state = current(job).state;
        return state === 'pending' || state === 'running';
      }))) throw new AgentApiError(429);
      const index = conversations.findIndex(item => item.id === id);
      if (list.length === 0 && index >= 0 && conversations[index].title === 'Nueva conversación') {
        const title = question.trim().replace(/\s+/g, ' ').replace(/^[¿¡]+|[?!]+$/g, '').slice(0, 80).trim();
        conversations[index] = { ...conversations[index], title: title && title !== 'Nueva conversación' ? title : 'Consulta empresarial' };
      }
      const created_at = timestamp();
      list.push({ id: jobId, question, state: 'pending', created_at, finished_at: null,
        error_code: null, restricted: false, result: null });
      submitted.set(jobId, now());
      return { id: jobId, state: 'pending' };
    },
  };
}
