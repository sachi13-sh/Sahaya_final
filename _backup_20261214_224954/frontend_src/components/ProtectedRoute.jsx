import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useApp } from '../context/AppContext';

export function ProtectedRoute({ children, requireAdmin = false }) {
  const { session } = useApp();
  const location = useLocation();

  if (!session?.token || !session?.user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (requireAdmin && session.user.role !== 'admin') {
    return <Navigate to="/finder" replace />;
  }

  return children;
}
