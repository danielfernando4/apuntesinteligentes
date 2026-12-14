import React, { useCallback, useEffect, useRef, useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { AlertCircle, BookOpen, Eye, Search } from 'lucide-react';
import { errorMessage, statusOf } from '../acceso_y_espacio_personal_del_estudiante/types';
import {
  Note,
  noteSubdivisionName,
  noteSubjectName,
  searchNotes,
} from './api';

export default function SearchPage() {
  const navigate = useNavigate();
  const [term, setTerm] = useState('');
  const [results, setResults] = useState<Note[]>([]);
  const [searched, setSearched] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [permissionError, setPermissionError] = useState('');
  const [authRequired, setAuthRequired] = useState(false);
  const requestSeq = useRef(0);

  const handleAuth = useCallback(
    (err: unknown) => {
      if (statusOf(err) === 401) {
        setAuthRequired(true);
        navigate('/login', {
          replace: true,
          state: { message: 'Debes iniciar sesión nuevamente' },
        });
        return true;
      }
      return false;
    },
    [navigate],
  );

  const handleSearch = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const cleaned = term.trim();
    if (!cleaned) {
      setError('El término de búsqueda es obligatorio');
      setResults([]);
      setSearched(false);
      return;
    }
    const seq = ++requestSeq.current;
    setLoading(true);
    setError('');
    setPermissionError('');
    try {
      const data = await searchNotes(cleaned);
      if (seq !== requestSeq.current) {
        return;
      }
      setResults(data || []);
      setSearched(true);
    } catch (err) {
      if (seq !== requestSeq.current) {
        return;
      }
      if (handleAuth(err)) {
        return;
      }
      if (statusOf(err) === 403) {
        setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
      } else {
        setError(errorMessage(err, 'No se pudo realizar la búsqueda'));
      }
      setResults([]);
      setSearched(true);
    } finally {
      if (seq === requestSeq.current) {
        setLoading(false);
      }
    }
  };

  return (
    <section data-testid="apuntes-search-page">
      <div className="mb-6">
        <div className="flex items-center gap-2 text-indigo-600">
          <Search className="h-5 w-5" aria-hidden="true" />
          <span className="text-xs font-semibold uppercase tracking-wide">Búsqueda de apuntes</span>
        </div>
        <h1 className="mt-1 text-2xl font-bold text-slate-900">Buscar apuntes</h1>
        <p className="mt-1 text-sm text-slate-500">
          Encuentra tus apuntes por texto en el título o en el contenido.
        </p>
      </div>

      {authRequired ? (
        <p
          data-testid="auth-required-message"
          role="alert"
          className="mb-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
        >
          Debes iniciar sesión para continuar
        </p>
      ) : null}

      {permissionError ? (
        <div
          data-testid="permission-error"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          <AlertCircle className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{permissionError}</span>
        </div>
      ) : null}

      {error ? (
        <div
          data-testid="error-banner"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          <AlertCircle className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      <form
        noValidate
        data-testid="busqueda-form"
        onSubmit={handleSearch}
        className="mb-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
      >
        <label htmlFor="search-term" className="mb-1 block text-sm font-medium text-slate-700">
          Término de búsqueda
        </label>
        <div className="flex flex-col gap-2 sm:flex-row">
          <input
            id="search-term"
            data-testid="busqueda-input"
            type="text"
            value={term}
            onChange={(event) => setTerm(event.target.value)}
            placeholder="Ej. derivación"
            className="flex-1 rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
          />
          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:opacity-60"
          >
            <Search className="h-4 w-4" aria-hidden="true" />
            {loading ? 'Buscando...' : 'Buscar'}
          </button>
        </div>
      </form>

      <div data-testid="busqueda-resultados" className="space-y-3">
        {loading ? (
          <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
            Buscando apuntes...
          </p>
        ) : searched && results.length === 0 ? (
          <div
            data-testid="busqueda-vacia"
            className="rounded-2xl border border-dashed border-slate-300 bg-white px-4 py-10 text-center text-sm text-slate-500"
          >
            No se encontraron apuntes
          </div>
        ) : searched ? (
          <ul className="space-y-3">
            {results.map((note) => (
              <li
                key={note.id}
                className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2 text-indigo-600">
                      <BookOpen className="h-4 w-4" aria-hidden="true" />
                      <NavLink
                        to={`/espacio-personal/apuntes/${note.id}`}
                        className="text-base font-semibold text-slate-900 hover:text-indigo-700 hover:underline"
                      >
                        {note.titulo}
                      </NavLink>
                    </div>
                    <p className="mt-1 text-xs text-slate-500">
                      {noteSubjectName(note)} · {noteSubdivisionName(note)}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => navigate(`/espacio-personal/apuntes/${note.id}`)}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-slate-700"
                  >
                    <Eye className="h-3.5 w-3.5" aria-hidden="true" />
                    Ver apunte
                  </button>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <p className="rounded-2xl border border-dashed border-slate-300 bg-white px-4 py-8 text-center text-sm text-slate-500">
            Ingresa un término para buscar tus apuntes.
          </p>
        )}
      </div>
    </section>
  );
}
