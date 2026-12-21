import { render, screen } from '@testing-library/react';
import App from './App';

test('renders the project navigation', () => {
  render(<App />);
  expect(screen.getByText(/welcome/i)).toBeInTheDocument();
  expect(screen.getByText('Excel Data')).toBeInTheDocument();
  expect(screen.getByText('User Manual')).toBeInTheDocument();
});
