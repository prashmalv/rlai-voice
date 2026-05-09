import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import CallDetail from './pages/CallDetail';

function App(){
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/call/:sid" element={<CallDetail />} />
      </Routes>
    </BrowserRouter>
  )
}
export default App;
