import React, { useCallback, useEffect, useState } from 'react';
import { NavLink, useNavigate, useParams } from 'react-router-dom';
import { AlertCircle, BookOpen, FolderTree } from 'lucide-react';
import { errorMessage, statusOf } from '../acceso_y_espacio_personal_del_estudiante/types';
import {
  getSubdivisionNotes,
  getSubjectNotes,
  NavigationSubdivisionNode,
  Note,
  noteSubdivisionName,
  noteSubjectName,
  SubdivisionNotesResponse,
  SubjectNotesResponse,
} from './api';

function childrenOf(node: NavigationSubdivisionNode): NavigationSubdivisionNode[] {
  return node.subdivisiones || node.children || [];
}

function notesOf(node: NavigationSubdivisionNode): Note[] {
  return node.apuntes || node.notes || [];
}

function renderSubdivisions(nodes: NavigationSubdivisionNode[], depth = 0): React.ReactNode {
  if (!nodes.length) {
    return null;
  }
  return (
    <ul className={depth === 0 ? 'space-y-2' : 'ml-4 mt-2 space-y-2 border-l border-indigo-100 pl-3'}>
      {nodes.map((node) => (
        <li key={node.id} className="rounded-xl border border-slate-200 bg-white p-3">
          <NavLink
            to={`/espacio-personal/apuntes/subdivision/${node.id}`}
            className="text-sm font-semibold text-slate-800 hover:text-indigo-700 hover:underline"
          >
            {node.nombre}
          </NavLink>
          {notesOf(node).length > 0 ? (
            <ul className="mt-2 space-y-1">
              {notesOf(node).map((note) => (
                <li key={note.id}>
                  <NavLink
                    to={`/espacio-personal/apuntes/${note.id}`}
                    className="text-xs text-slate-600 hover:text-indigo-700 hover:underline"
                  >
                    {note.titulo}
                  </NavLink>
                </li>
              ))}
            </ul>
          ) : null}
          {renderSubdivisions(childrenOf(node), depth + 1)}
        </li>
      ))}
    </ul>
  );
}

function NotesList({ notes }: { notes: Note[] }) {
  if (notes.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-6 text-center text-sm text-slate-500">
        No hay apuntes directos en esta ubicación.
      </p>
    );
  }
  return (
    <ul className="space-y-2">
      {notes.map((note) => (
        <li
          key={note.id}
          className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-white p-3"
        >
          <div>
            <NavLink
              to={`/espacio-personal/apuntes/${note.id}`}
              className="text-sm font-semibold text-slate-900 hover:text-indigo-700 hover:underline"
            >
              {note.titulo}
            </NavLink>
            <p className="mt-1 text-xs text-slate-500">
              {noteSubjectName(note)} · {noteSubdivisionName(note)}
            </p>
          </div>
          <NavLink
            to={`/espacio-personal/apuntes/${note.id}`}
            className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            Ver apunte
          </NavLink>
        </li>
      ))}
    </ul>
  );
}

export function SubjectNotesPage() {
  const { materiaId } = useParams<{ materiaId: string }>();
  const navigate = useNavigate();
  const [data, setData] = useState<SubjectNotesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [permissionError, setPermissionError] = useState('');

  const handleError = useCallback(
    (err: unknown, fallback: string) => {
      if (statusOf(err) === 401) {
        navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
        return;
      }
      if (statusOf(err) === 403) {
        setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
        return;
      }
      setError(errorMessage(err, fallback));
    },
    [navigate],
  );

  useEffect(() => {
    let active = true;
    const run = async () => {
      if (!materiaId) {
        return;
      }
      setLoading(true);
      setError('');
      setPermissionError('');
      try {
        const response = await getSubjectNotes(materiaId);
        if (active) {
          setData(response);
        }
      } catch (err) {
        if (active) {
          handleError(err, 'No se pudo cargar la materia');
          setData(null);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };
    void run();
    return () => {
      active = false;
    };
  }, [materiaId, handleError]);

  if (loading) {
    return (
      <section data-testid="subject-notes-page">
        <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Cargando materia...
        </p>
      </section>
    );
  }

  const subdivisions = data?.subdivisiones || data?.children || [];
  const notes = data?.apuntes || data?.notes || [];

  return (
    <section data-testid="subject-notes-page">
      <div className="mb-6">
        <button
          type="button"
          onClick={() => navigate('/espacio-personal/apuntes')}
          className="text-sm font-medium text-indigo-600 hover:text-indigo-700"
        >
          Volver a apuntes
        </button>
        <div className="mt-2 flex items-center gap-2 text-indigo-600">
          <FolderTree className="h-5 w-5" aria-hidden="true" />
          <h1 className="text-2xl font-bold text-slate-900">
            {data?.materia_nombre || 'Materia'}
          </h1>
        </div>
      </div>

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

      {data ? (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="mb-3 text-base font-semibold text-slate-900">Subdivisiones</h2>
            {subdivisions.length === 0 ? (
              <p className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-6 text-center text-sm text-slate-500">
                Esta materia no tiene subdivisiones.
              </p>
            ) : (
              renderSubdivisions(subdivisions)
            )}
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-3 flex items-center gap-2 text-indigo-600">
              <BookOpen className="h-4 w-4" aria-hidden="true" />
              <h2 className="text-base font-semibold text-slate-900">Apuntes de la materia</h2>
            </div>
            <NotesList notes={notes} />
          </div>
        </div>
      ) : null}
    </section>
  );
}

export function SubdivisionNotesPage() {
  const { subdivisionId } = useParams<{ subdivisionId: string }>();
  const navigate = useNavigate();
  const [data, setData] = useState<SubdivisionNotesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [permissionError, setPermissionError] = useState('');

  const handleError = useCallback(
    (err: unknown, fallback: string) => {
      if (statusOf(err) === 401) {
        navigate('/login', { replace: true, state: { message: 'Debes iniciar sesión nuevamente' } });
        return;
      }
      if (statusOf(err) === 403) {
        setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
        return;
      }
      setError(errorMessage(err, fallback));
    },
    [navigate],
  );

  useEffect(() => {
    let active = true;
    const run = async () => {
      if (!subdivisionId) {
        return;
      }
      setLoading(true);
      setError('');
      setPermissionError('');
      try {
        const response = await getSubdivisionNotes(subdivisionId);
        if (active) {
          setData(response);
        }
      } catch (err) {
        if (active) {
          handleError(err, 'No se pudo cargar la subdivisión');
          setData(null);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };
    void run();
    return () => {
      active = false;
    };
  }, [subdivisionId, handleError]);

  if (loading) {
    return (
      <section data-testid="subdivision-notes-page">
        <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Cargando subdivisión...
        </p>
      </section>
    );
  }

  const children = data?.subdivisiones || data?.children || [];
  const notes = data?.apuntes || data?.notes || [];

  return (
    <section data-testid="subdivision-notes-page">
      <div className="mb-6">
        <button
          type="button"
          onClick={() => navigate('/espacio-personal/apuntes')}
          className="text-sm font-medium text-indigo-600 hover:text-indigo-700"
        >
          Volver a apuntes
        </button>
        <div className="mt-2 flex items-center gap-2 text-indigo-600">
          <FolderTree className="h-5 w-5" aria-hidden="true" />
          <h1 className="text-2xl font-bold text-slate-900">{data?.nombre || 'Subdivisión'}</h1>
        </div>
      </div>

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

      {data ? (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="mb-3 text-base font-semibold text-slate-900">Subdivisiones hijas</h2>
            {children.length === 0 ? (
              <p className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-6 text-center text-sm text-slate-500">
                Esta subdivisión no tiene hijas.
              </p>
            ) : (
              renderSubdivisions(children)
            )}
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-3 flex items-center gap-2 text-indigo-600">
              <BookOpen className="h-4 w-4" aria-hidden="true" />
              <h2 className="text-base font-semibold text-slate-900">Apuntes directos</h2>
            </div>
            <NotesList notes={notes} />
          </div>
        </div>
      ) : null}
    </section>
  );
}
