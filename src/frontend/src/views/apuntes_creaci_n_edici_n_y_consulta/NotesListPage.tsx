import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  Edit3,
  Eye,
  FolderTree,
  Plus,
  Search,
  Trash2,
  X,
} from 'lucide-react';
import { errorMessage, statusOf } from '../acceso_y_espacio_personal_del_estudiante/types';
import {
  deleteNote,
  getNavigation,
  listNotes,
  listNotesFiltered,
  NavigationSubjectNode,
  NavigationSubdivisionNode,
  Note,
  noteSubdivisionName,
  noteSubjectName,
} from './api';

function navChildren(
  node: NavigationSubdivisionNode | NavigationSubjectNode | undefined,
) {
  if (!node) {
    return [];
  }
  return node.subdivisiones || node.children || [];
}

function renderTreeSubdivisions(
  nodes: NavigationSubdivisionNode[],
  depth = 0,
): React.ReactNode {
  if (!nodes.length) {
    return null;
  }
  return (
    <ul className={depth === 0 ? 'mt-2 space-y-1' : 'ml-4 border-l border-indigo-100 pl-3 space-y-1'}>
      {nodes.map((node) => (
        <li key={node.id}>
          <div className="flex flex-wrap items-center gap-2">
            <NavLink
              to={`/espacio-personal/apuntes/subdivision/${node.id}`}
              className="text-sm text-indigo-700 hover:text-indigo-900 hover:underline"
            >
              {node.nombre}
            </NavLink>
          </div>
          {renderTreeSubdivisions(navChildren(node), depth + 1)}
        </li>
      ))}
    </ul>
  );
}

export default function NotesListPage() {
  const navigate = useNavigate();
  const [notes, setNotes] = useState<Note[]>([]);
  const [tree, setTree] = useState<NavigationSubjectNode[]>([]);
  const [loading, setLoading] = useState(true);
  const [generalError, setGeneralError] = useState('');
  const [permissionError, setPermissionError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const [authRequired, setAuthRequired] = useState(false);
  const [term, setTerm] = useState('');
  const [subjectFilter, setSubjectFilter] = useState('');
  const [subdivisionFilter, setSubdivisionFilter] = useState('');
  const [activeFilter, setActiveFilter] = useState<{
    q: string;
    materia_id: string;
    subdivision_id: string;
  } | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Note | null>(null);
  const [deleteError, setDeleteError] = useState('');
  const [deleting, setDeleting] = useState(false);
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

  const loadNotes = useCallback(
    async (filter: typeof activeFilter = null) => {
      const seq = ++requestSeq.current;
      setLoading(true);
      setGeneralError('');
      setPermissionError('');
      try {
        const data = filter
          ? await listNotesFiltered({
              q: filter.q || undefined,
              materia_id: filter.materia_id || undefined,
              subdivision_id: filter.subdivision_id || undefined,
            })
          : await listNotes();
        if (seq === requestSeq.current) {
          setNotes(data || []);
          setActiveFilter(filter);
        }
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
          setGeneralError(errorMessage(err, 'No se pudieron cargar tus apuntes'));
        }
        setNotes([]);
      } finally {
        if (seq === requestSeq.current) {
          setLoading(false);
        }
      }
    },
    [handleAuth],
  );

  useEffect(() => {
    let active = true;
    const loadTree = async () => {
      try {
        const data = await getNavigation();
        if (active) {
          setTree(data || []);
        }
      } catch (err) {
        if (!active) {
          return;
        }
        if (statusOf(err) === 403) {
          setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
        }
      }
    };
    void loadNotes();
    void loadTree();
    return () => {
      active = false;
    };
  }, [loadNotes]);

  const selectedSubjectNode = useMemo(
    () => tree.find((subject) => subject.id === subjectFilter),
    [tree, subjectFilter],
  );

  const subdivisionOptions = useMemo(() => {
    const nodes = navChildren(selectedSubjectNode);
    const result: Array<{ id: string; nombre: string; depth: number }> = [];
    const walk = (items: NavigationSubdivisionNode[], depth: number) => {
      for (const item of items) {
        result.push({ id: item.id, nombre: item.nombre, depth });
        walk(navChildren(item), depth + 1);
      }
    };
    walk(nodes, 0);
    return result;
  }, [selectedSubjectNode]);

  const handleSubjectFilterChange = (value: string) => {
    setSubjectFilter(value);
    setSubdivisionFilter('');
  };

  const handleFilterSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSuccessMessage('');
    await loadNotes({
      q: term.trim(),
      materia_id: subjectFilter,
      subdivision_id: subdivisionFilter,
    });
  };

  const handleClearFilters = async () => {
    setTerm('');
    setSubjectFilter('');
    setSubdivisionFilter('');
    setSuccessMessage('');
    await loadNotes(null);
  };

  const openDelete = (note: Note) => {
    setDeleteTarget(note);
    setDeleteError('');
  };

  const closeDelete = () => {
    if (deleting) {
      return;
    }
    setDeleteTarget(null);
    setDeleteError('');
  };

  const confirmDelete = async () => {
    if (!deleteTarget) {
      return;
    }
    setDeleting(true);
    setDeleteError('');
    try {
      await deleteNote(deleteTarget.id);
      setDeleteTarget(null);
      setSuccessMessage('Apunte eliminado correctamente');
      await loadNotes(activeFilter);
    } catch (err) {
      if (handleAuth(err)) {
        return;
      }
      setDeleteError(errorMessage(err, 'No se pudo eliminar el apunte'));
    } finally {
      setDeleting(false);
    }
  };

  return (
    <section data-testid="apuntes-page">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-indigo-600">
            <BookOpen className="h-5 w-5" aria-hidden="true" />
            <span className="text-xs font-semibold uppercase tracking-wide">Tus apuntes</span>
          </div>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">Apuntes</h1>
          <p className="mt-1 text-sm text-slate-500">
            Organiza, busca y consulta tus apuntes por materia y subdivisión.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <NavLink
            to="/espacio-personal/apuntes/buscar"
            className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
          >
            <Search className="h-4 w-4" aria-hidden="true" />
            Búsqueda avanzada
          </NavLink>
          <button
            type="button"
            data-testid="nuevo-apunte-button"
            onClick={() => navigate('/espacio-personal/apuntes/nuevo')}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            Nuevo apunte
          </button>
        </div>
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

      {generalError ? (
        <div
          data-testid="error-banner"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          <AlertCircle className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{generalError}</span>
        </div>
      ) : null}

      {successMessage ? (
        <div
          data-testid="action-success-message"
          role="status"
          className="mb-4 flex items-start gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{successMessage}</span>
        </div>
      ) : null}

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_320px]">
        <div className="space-y-6">
          <form
            noValidate
            data-testid="apuntes-search-form"
            onSubmit={handleFilterSubmit}
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <h2 className="text-base font-semibold text-slate-900">Filtrar apuntes</h2>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <div>
                <label htmlFor="apuntes-term" className="mb-1 block text-sm font-medium text-slate-700">
                  Término de búsqueda
                </label>
                <input
                  id="apuntes-term"
                  data-testid="apuntes-search-term"
                  type="text"
                  value={term}
                  onChange={(event) => setTerm(event.target.value)}
                  placeholder="Texto del título o contenido"
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                />
              </div>
              <div>
                <label htmlFor="apuntes-subject-filter" className="mb-1 block text-sm font-medium text-slate-700">
                  Materia
                </label>
                <select
                  id="apuntes-subject-filter"
                  data-testid="apuntes-subject-filter"
                  value={subjectFilter}
                  onChange={(event) => handleSubjectFilterChange(event.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                >
                  <option value="">Todas las materias</option>
                  {tree.map((subject) => (
                    <option key={subject.id} value={subject.id}>
                      {subject.nombre}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label htmlFor="apuntes-subdivision-filter" className="mb-1 block text-sm font-medium text-slate-700">
                  Subdivisión
                </label>
                <select
                  id="apuntes-subdivision-filter"
                  data-testid="apuntes-subdivision-filter"
                  value={subdivisionFilter}
                  onChange={(event) => setSubdivisionFilter(event.target.value)}
                  disabled={!subjectFilter}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 disabled:bg-slate-100"
                >
                  <option value="">Todas las subdivisiones</option>
                  {subdivisionOptions.map((item) => (
                    <option key={item.id} value={item.id}>
                      {`${'  '.repeat(item.depth)}${item.nombre}`}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <div className="mt-4 flex flex-wrap items-center gap-2">
              <button
                type="submit"
                className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
              >
                <Search className="h-4 w-4" aria-hidden="true" />
                Buscar
              </button>
              <button
                type="button"
                onClick={handleClearFilters}
                className="rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
              >
                Limpiar filtros
              </button>
            </div>
          </form>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-base font-semibold text-slate-900">Mis apuntes</h2>
              <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700">
                {notes.length} {notes.length === 1 ? 'apunte' : 'apuntes'}
              </span>
            </div>
            <div className="overflow-x-auto">
              <table data-testid="apuntes-list" className="w-full min-w-[560px] border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-500">
                    <th className="px-2 py-2 font-semibold">Título</th>
                    <th className="px-2 py-2 font-semibold">Materia</th>
                    <th className="px-2 py-2 font-semibold">Subdivisión</th>
                    <th className="px-2 py-2 text-right font-semibold">Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  {loading && notes.length === 0 ? (
                    <tr>
                      <td colSpan={4} className="px-2 py-8 text-center text-slate-500">
                        Cargando apuntes...
                      </td>
                    </tr>
                  ) : notes.length === 0 ? (
                    <tr>
                      <td colSpan={4} className="px-2 py-8 text-center text-slate-500">
                        <span data-testid="apuntes-empty">No se encontraron apuntes</span>
                      </td>
                    </tr>
                  ) : (
                    notes.map((note) => (
                      <tr key={note.id} className="border-b border-slate-100 last:border-0">
                        <td className="px-2 py-3 font-medium text-slate-900">
                          <NavLink
                            to={`/espacio-personal/apuntes/${note.id}`}
                            className="hover:text-indigo-700 hover:underline"
                          >
                            {note.titulo}
                          </NavLink>
                        </td>
                        <td className="px-2 py-3 text-slate-600">{noteSubjectName(note)}</td>
                        <td className="px-2 py-3 text-slate-600">{noteSubdivisionName(note)}</td>
                        <td className="px-2 py-3">
                          <div className="flex flex-wrap justify-end gap-1.5">
                            <button
                              type="button"
                              onClick={() => navigate(`/espacio-personal/apuntes/${note.id}`)}
                              className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
                            >
                              <Eye className="h-3.5 w-3.5" aria-hidden="true" />
                              Ver apunte
                            </button>
                            <button
                              type="button"
                              onClick={() => navigate(`/espacio-personal/apuntes/${note.id}/editar`)}
                              className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
                            >
                              <Edit3 className="h-3.5 w-3.5" aria-hidden="true" />
                              Editar
                            </button>
                            <button
                              type="button"
                              data-testid="apunte-delete"
                              onClick={() => openDelete(note)}
                              className="inline-flex items-center gap-1 rounded-lg border border-red-200 px-2.5 py-1.5 text-xs font-medium text-red-700 transition hover:bg-red-50"
                            >
                              <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                              Eliminar
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <aside className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-indigo-600">
            <FolderTree className="h-4 w-4" aria-hidden="true" />
            <h2 className="text-sm font-semibold uppercase tracking-wide">Navegación</h2>
          </div>
          <div data-testid="apuntes-tree">
            {tree.length === 0 ? (
              <p className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-3 py-6 text-center text-xs text-slate-500">
                Aún no tienes materias en tu estructura académica.
              </p>
            ) : (
              <ul className="space-y-2">
                {tree.map((subject) => (
                  <li key={subject.id} data-testid="apunte-tree-node">
                    <NavLink
                      to={`/espacio-personal/apuntes/materia/${subject.id}`}
                      className="text-sm font-semibold text-slate-800 hover:text-indigo-700 hover:underline"
                    >
                      {subject.nombre}
                    </NavLink>
                    {renderTreeSubdivisions(navChildren(subject))}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </aside>
      </div>

      {deleteTarget ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 px-4 py-6">
          <div
            role="dialog"
            aria-modal="true"
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl"
          >
            <div className="flex items-start justify-between gap-4">
              <h2 className="text-lg font-semibold text-slate-900">Eliminar apunte</h2>
              <button
                type="button"
                aria-label="Cerrar"
                onClick={closeDelete}
                className="rounded-lg p-1 text-slate-400 transition hover:bg-slate-100 hover:text-slate-600"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>
            <p className="mt-3 text-sm text-slate-600">
              ¿Seguro que deseas eliminar el apunte <strong>{deleteTarget.titulo}</strong>?
            </p>
            {deleteError ? (
              <p
                role="alert"
                data-testid="modal-error"
                className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
              >
                {deleteError}
              </p>
            ) : null}
            <div className="mt-5 flex justify-end gap-2">
              <button
                type="button"
                onClick={closeDelete}
                disabled={deleting}
                className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
              >
                Cancelar
              </button>
              <button
                type="button"
                data-testid="apunte-delete-confirm"
                onClick={confirmDelete}
                disabled={deleting}
                className="rounded-lg bg-red-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-red-700 disabled:opacity-60"
              >
                {deleting ? 'Eliminando...' : 'Confirmar eliminación'}
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </section>
  );
}
