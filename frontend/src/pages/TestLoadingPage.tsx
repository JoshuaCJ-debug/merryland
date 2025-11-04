import { h } from 'preact';
import { useEffect, useState } from 'preact/hooks';

const TestLoadingPage = () => {
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(false);
    }, 3000); // Show loading for 3 seconds

    return () => clearTimeout(timer);
  }, []);

  if (loading) {
    return null; // This will trigger the Suspense fallback
  }

  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      height: '100vh',
      padding: '20px',
      textAlign: 'center'
    }}>
      <h1>Loading Component Test</h1>
      <p>The loading animation should have been visible for 3 seconds before this message appeared.</p>
      <p>If you saw the book animation, then it's working correctly!</p>
    </div>
  );
};

export default TestLoadingPage;
