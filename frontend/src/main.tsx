import { h } from 'preact';
import { render } from 'preact';
import { BrowserRouter } from 'react-router-dom';
import App from './App';
import './styles.css';

// Get the root element
const rootElement = document.getElementById('root');

if (!rootElement) {
  throw new Error('Failed to find the root element');
}

// Render the app
render(
  <BrowserRouter>
    <App />
  </BrowserRouter>,
  rootElement
);
