import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { AgentAnswer, splitAnswer } from './AgentAnswer';

describe('AgentAnswer', () => {
  it('renderiza bloques convencionales y compactos', () => {
    expect(splitAnswer('Ejemplo ```python print("Hola, mundo!") ```')[1]).toMatchObject({ kind: 'code', language: 'python', text: 'print("Hola, mundo!") ' });
    const { container } = render(<AgentAnswer answer={'Ejemplo\n```python\nprint("Hola")\n```'} />);
    expect(container.querySelector('pre code')?.textContent).toBe('print("Hola")');
    expect(screen.getByRole('button', { name: 'Copiar código' })).toBeInTheDocument();
  });
  it('no interpreta HTML generado por el modelo', () => {
    const { container } = render(<AgentAnswer answer={'<img src=x onerror=alert(1) />'} />);
    expect(container.querySelector('img')).toBeNull();
    expect(screen.getByText('<img src=x onerror=alert(1) />')).toBeInTheDocument();
  });
});
