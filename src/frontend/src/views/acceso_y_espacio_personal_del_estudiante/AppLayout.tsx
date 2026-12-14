import React from 'react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { BookOpen, FolderTree, GraduationCap, Home, LogOut, Settings, UserRound } from 'lucide-react';
import { apiRequest } from '@/api/client';
import { useAuth } from './AuthContext';
import { errorMessage, MODULE_API, Preferences } from './types';

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    'inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition',
    isActive ? 'bg-indigo-100 text-indigo-700' : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900',
  ].join(' ');

export default function AppLayout() {
  const { student, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [loggingOut, setLoggingOut] = React.useState(false);
  const [logoutError, setLogoutError] = React.useState('');
  const [theme, setTheme] = React.useState<'claro' | 'oscuro'>('claro');

  React.useEffect(() => {
    let active = true;
    const loadTheme = async () => {
      try {
        const prefs = await apiRequest<Preferences>(`${MODULE_API}/preferencias`);
        if (active && (prefs.theme === 'oscuro' || prefs.theme === 'claro')) {
          setTheme(prefs.theme);
        }
      } catch {
        // Preferences are optional for rendering the layout.
      }
    };
    if (student) {
      void loadTheme();
    }
    return () => {
      active = false;
    };
  }, [student, location.pathname]);

  React.useEffect(() => {
    const handleThemeUpdated = (event: Event) => {
      const detail = (event as CustomEvent<string>).detail;
      if (detail === 'oscuro' || detail === 'claro') {
        setTheme(detail);
      }
    };
    window.addEventListener('kosmo:theme-updated', handleThemeUpdated);
    return () => {
      window.removeEventListener('kosmo:theme-updated', handleThemeUpdated);
    };
  }, []);

  const dark = theme === 'oscuro';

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
    <div data-theme={theme} data-testid="app-shell" className={`min-h-screen ${dark ? 'bg-slate-950 text-slate-100' : 'bg-slate-50 text-slate-900'}`}>
      <header
        className={`sticky top-0 z-10 border-b backdrop-blur ${
          dark ? 'border-slate-800 bg-slate-900/90' : 'border-slate-200 bg-white/90'
        }`}
      >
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
            <NavLink to="/espacio-personal/estructura-academica" className={navLinkClass}>
              <FolderTree className="h-4 w-4" aria-hidden="true" />
              Estructura Académica
            </NavLink>
            <NavLink to="/espacio-personal/apuntes" className={navLinkClass}>
              <BookOpen className="h-4 w-4" aria-hidden="true" />
              Apuntes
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
