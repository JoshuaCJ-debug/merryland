import { h } from 'preact';
import { JSX } from 'preact';

const Loading = (): JSX.Element => (
  <div className="loader">
    <svg viewBox="0 0 64 64" className="book">
      <path className="cover" d="M8 8h24v48H8z" />
      <path className="cover" d="M32 8h24v48H32z" />
      <path className="page" d="M16 12h16v40H16z" />
      <path className="page" d="M32 12h16v40H32z" />
    </svg>
    <p>.... Loading your classes ....</p>
  </div>
);

export default Loading;
