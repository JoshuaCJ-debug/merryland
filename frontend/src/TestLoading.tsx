import React from 'react';
import Loading from './components/Loading';

const TestLoading = () => {
  return (
    <div style={{ 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      height: '100vh',
      backgroundColor: '#f0f2f5'
    }}>
      <div style={{ textAlign: 'center' }}>
        <h2>Testing Loading Component</h2>
        <Loading />
      </div>
    </div>
  );
};

export default TestLoading;
