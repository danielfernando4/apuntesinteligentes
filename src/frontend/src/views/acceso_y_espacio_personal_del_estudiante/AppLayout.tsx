import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { BookOpen, GraduationCap, Home, LogOut, Settings, UserRound } from 'lucide-react';
import { useAuth } from './AuthContext';
import { errorMessage } from './types';

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    'inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition',
    isActive ? 'bg-indigo-100 text-indigo-700' : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900',
  ].join(' ');

export default function AppLayout() {
  const { student, logout } = useAuth();
  const navigate = useNavigate();
  const [loggingOut, setLoggingOut] = React.useState(false);
  const [logoutError, setLogoutError] = React.useState('');

  const handleLogout = async () => {
    if (loggingOut) {
      return;
    }
    setLoggingOut(true);
    setLogoutError('');
    try {
      await logout();
      navigate('/login', { replace: true });
    } catch (error) {
      setLogoutError(errorMessage(error, 'No se pudo cerrar la sesión'));
    } finally {
      setLoggingOut(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/90 backdrop-blur">
        <div className="mx-auto max-w-5xl px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 text-white">
              <GraduationCap className="h-5 w-5" aria-hidden="true" />
            </span>
            <div>
              <p className="text-sm font-semibold leading-tight">ApuntesInteligentes</p>
              <p className="text-xs text-slate-500 leading-tight">{student?.email}</p>
            </div>
          </div>

          <nav className="flex items-center gap-1" aria-label="Navegación principal">
            <NavLink to="/espacio-personal" end className={navLinkClass}>
              <Home className="h-4 w-4" aria-hidden="true" />
              Inicio
            </NavLink>
            <NavLink to="/espacio-personal/perfil" className={navLinkClass}>
              <UserRound className="h-4 w-4" aria-hidden="true" />
              Perfil
            </NavLink>
            <NavLink to="/espacio-personal/preferencias" className={navLinkClass}>
              <Settings className="h-4 w-4" aria-hidden="true" />
              Preferencias
            </NavLink>
          </nav>

          <button
            type="button"
            data-testid="logout-button"
            onClick={handleLogout}
            disabled={loggingOut}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <LogOut className="h-4 w-4" aria-hidden="true" />
            {loggingOut ? 'Cerrando sesión...' : 'Cerrar sesión'}
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-8">
        {logoutError ? (
          <p role="alert" className="mb-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {logoutError}
          </p>
        ) : null}
        <div className="mb-6 flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-indigo-600">
          <BookOpen className="h-4 w-4" aria-hidden="true" />
          Espacio personal del estudiante
        </div>
        <Outlet />
      </main>
    </div>
  );
}
