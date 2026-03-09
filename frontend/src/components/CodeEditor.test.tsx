import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import CodeEditor from './CodeEditor';

describe('CodeEditor', () => {
  it('renders code editor with toolbar', () => {
    const mockOnChange = vi.fn();
    render(
      <CodeEditor
        value="console.log('test')"
        onChange={mockOnChange}
        language="javascript"
      />
    );

    expect(screen.getByLabelText(/language/i)).toBeInTheDocument();
  });

  it('displays language selector', () => {
    const mockOnChange = vi.fn();
    render(
      <CodeEditor
        value="print('test')"
        onChange={mockOnChange}
        language="python"
      />
    );

    const select = screen.getByRole('combobox');
    expect(select).toBeInTheDocument();
  });
});
