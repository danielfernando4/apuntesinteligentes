import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  Edit3,
  FolderInput,
  Trash2,
  X,
} from 'lucide-react';
import { errorMessage, statusOf } from '../acceso_y_espacio_personal_del_estudiante/types';
import {
  deleteNote,
  flattenSubdivisions,
  getNote,
  listSubjects,
  listSubdivisions,
  moveNote,
  Note,
  noteSubdivisionName,
  noteSubjectName,
  SubjectOption,
} from './api';

export default function NoteDetailPage() {
  const { apunteId } = useParams<{ apunteId: string }>();
  const navigate = useNavigate();
  const [note, setNote] = useState<Note | null>(null);
  const [loading, setLoading] = useState(true);
  const [generalError, setGeneralError] = useState('');
  const [permissionError, setPermissionError] = useState('');
  const [authRequired, setAuthRequired] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');

  const [subjects, setSubjects] = useState<SubjectOption[]>([]);
  const [moveSubject, setMoveSubject] = useState('');
  const [moveSubdivision, setMoveSubdivision] = useState('');
  const [moveSubdivisions, setMoveSubdivisions] = useState<Array<{ id: string; label: string }>>([]);
  const [moving, setMoving] = useState(false);
  const [moveError, setMoveError] = useState('');

  const [confirmDeleteOpen, setConfirmDeleteOpen] = useState(false);
  const [deleteError, setDeleteError] = useState('');
  const [deleting, setDeleting] = useState(false);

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

  const loadSubdivisions = useCallback(async (subjectId: string) => {
    if (!subjectId) {
      setMoveSubdivisions([]);
      return;
    }
    try {
      const data = await listSubdivisions(subjectId);
      setMoveSubdivisions(
        flattenSubdivisions(data || []).map(({ node, depth }) => ({
          id: node.id,
          label: `${'— '.repeat(depth)}${node.nombre}`,
        })),
      );
    } catch {
      setMoveSubdivisions([]);
    }
  }, []);

  useEffect(() => {
    let active = true;
    setNote(null);
    setGeneralError('');
    setPermissionError('');
    setSuccessMessage('');
    setMoveError('');
    setConfirmDeleteOpen(false);
    setDeleteError('');
    const run = async () => {
      if (!apunteId) {
        return;
      }
      setLoading(true);
      try {
        const data = await getNote(apunteId);
        if (!active) {
          return;
        }
        setNote(data);
        const initialSubject = data.materia_id || data.subject_id || '';
        setMoveSubject(initialSubject);
        setMoveSubdivision(data.subdivision_id || '');
        try {
          const subjectList = await listSubjects();
          if (active) {
            setSubjects(subjectList || []);
          }
        } catch {
          if (active) {
            setSubjects([]);
          }
        }
        try {
          const subdivisionList = await listSubdivisions(initialSubject);
          if (active) {
            setMoveSubdivisions(
              flattenSubdivisions(subdivisionList || []).map(({ node, depth }) => ({
                id: node.id,
                label: `${'— '.repeat(depth)}${node.nombre}`,
              })),
            );
          }
        } catch {
          if (active) {
            setMoveSubdivisions([]);
          }
        }
      } catch (err) {
        if (!active) {
          return;
        }
        if (handleAuth(err)) {
          return;
        }
        if (statusOf(err) === 403) {
          setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
        } else if (statusOf(err) === 404) {
          setGeneralError(errorMessage(err, 'El apunte no existe'));
        } else {
          setGeneralError(errorMessage(err, 'No se pudo cargar el apunte'));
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
  }, [apunteId, handleAuth]);

  const handleMoveSubjectChange = async (value: string) => {
    setMoveSubject(value);
    setMoveSubdivision('');
    await loadSubdivisions(value);
  };

  const handleMove = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!note) {
      return;
    }
    if (!moveSubject) {
      setMoveError('La materia es obligatoria');
      return;
    }
    if (!moveSubdivision) {
      setMoveError('La subdivisión es obligatoria');
      return;
    }
    setMoving(true);
    setMoveError('');
    setGeneralError('');
    setPermissionError('');
    setSuccessMessage('');
    try {
      const updated = await moveNote(note.id, {
        materia_id: moveSubject,
        subdivision_id: moveSubdivision,
      });
      setNote(updated);
      setMoveSubject(updated.materia_id || updated.subject_id || '');
      setMoveSubdivision(updated.subdivision_id || '');
      setSuccessMessage('Ubicación actualizada correctamente');
    } catch (err) {
      if (handleAuth(err)) {
        return;
      }
      if (statusOf(err) === 403) {
        setPermissionError(errorMessage(err, 'No tiene permiso para acceder a esos datos'));
      }
      setMoveError(errorMessage(err, 'No se pudo reorganizar el apunte'));
    } finally {
      setMoving(false);
    }
  };

  const handleDelete = async () => {
    if (!note) {
      return;
    }
    setDeleting(true);
    setDeleteError('');
    try {
      await deleteNote(note.id);
      setConfirmDeleteOpen(false);
      navigate('/espacio-personal/apuntes');
    } catch (err) {
      if (handleAuth(err)) {
        return;
      }
      setDeleteError(errorMessage(err, 'No se pudo eliminar el apunte'));
    } finally {
      setDeleting(false);
    }
  };

  if (loading) {
    return (
      <section data-testid="apunte-read-mode">
        <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Cargando apunte...
        </p>
      </section>
    );
  }

  return (
    <section data-testid="apunte-read-mode">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
        <button
          type="button"
          onClick={() => navigate('/espacio-personal/apuntes')}
          className="inline-flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-700"
        >
          Volver a apuntes
        </button>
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

      {note ? (
        <>
          <article
            data-testid="apunte-readonly"
            className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="flex items-center gap-2 text-indigo-600">
                  <BookOpen className="h-4 w-4" aria-hidden="true" />
                  <span className="text-xs font-semibold uppercase tracking-wide">Modo lectura</span>
                </div>
                <h1 className="mt-1 text-2xl font-bold text-slate-900">{note.titulo}</h1>
                <p
                  data-testid="apunte-ubicacion"
                  className="mt-2 inline-flex flex-wrap items-center gap-2 rounded-full bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-700"
                >
                  <span>{noteSubjectName(note) || 'Materia'}</span>
                  <span aria-hidden="true">·</span>
                  <span>{noteSubdivisionName(note) || 'Subdivisión'}</span>
                </p>
              </div>
            </div>
            <div
              data-testid="apunte-contenido"
              className="prose prose-slate mt-5 max-w-none whitespace-pre-wrap rounded-xl border border-slate-100 bg-slate-50 p-4 text-sm text-slate-800"
              dangerouslySetInnerHTML={{ __html: note.contenido }}
            />
          </article>
          <div className="mt-3 flex justify-end">
            <button
              type="button"
              onClick={() => navigate(`/espacio-personal/apuntes/${note.id}/editar`)}
              className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
            >
              <Edit3 className="h-4 w-4" aria-hidden="true" />
              Editar
            </button>
          </div>

          <div className="mt-6 grid gap-6 lg:grid-cols-2">
            <form
              noValidate
              data-testid="apunte-move"
              onSubmit={handleMove}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="mb-4 flex items-center gap-2 text-indigo-600">
                <FolderInput className="h-4 w-4" aria-hidden="true" />
                <h2 className="text-base font-semibold text-slate-900">Reorganizar apunte</h2>
              </div>
              <div className="space-y-3">
                <div>
                  <label htmlFor="move-subject" className="mb-1 block text-sm font-medium text-slate-700">
                    Materia
                  </label>
                  <select
                    id="move-subject"
                    data-testid="move-subject-select"
                    value={moveSubject}
                    onChange={(event) => void handleMoveSubjectChange(event.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                  >
                    <option value="">Selecciona una materia</option>
                    {subjects.map((subject) => (
                      <option key={subject.id} value={subject.id}>
                        {subject.nombre}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label htmlFor="move-subdivision" className="mb-1 block text-sm font-medium text-slate-700">
                    Subdivisión
                  </label>
                  <select
                    id="move-subdivision"
                    data-testid="move-subdivision-select"
                    value={moveSubdivision}
                    onChange={(event) => setMoveSubdivision(event.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
                  >
                    <option value="">Selecciona una subdivisión</option>
                    {moveSubdivisions.map((item) => (
                      <option key={item.id} value={item.id}>
                        {item.label}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
              {moveError ? (
                <p
                  role="alert"
                  data-testid="move-error"
                  className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
                >
                  {moveError}
                </p>
              ) : null}
              <div className="mt-4">
                <button
                  type="submit"
                  disabled={moving}
                  className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60"
                >
                  <FolderInput className="h-4 w-4" aria-hidden="true" />
                  {moving ? 'Reorganizando...' : 'Reorganizar'}
                </button>
              </div>
            </form>

            <div className="rounded-2xl border border-red-100 bg-white p-5 shadow-sm">
              <h2 className="text-base font-semibold text-slate-900">Eliminar apunte</h2>
              <p className="mt-1 text-sm text-slate-500">
                Esta acción borra el apunte definitivamente y no afecta a otros apuntes.
              </p>
              <button
                type="button"
                data-testid="apunte-delete"
                onClick={() => {
                  setConfirmDeleteOpen(true);
                  setDeleteError('');
                }}
                className="mt-4 inline-flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm font-semibold text-red-700 transition hover:bg-red-100"
              >
                <Trash2 className="h-4 w-4" aria-hidden="true" />
                Eliminar apunte
              </button>
            </div>
          </div>
        </>
      ) : (
        <div
          data-testid="apunte-detail-empty"
          className="rounded-2xl border border-dashed border-slate-300 bg-white px-4 py-10 text-center text-sm text-slate-500"
        >
          No se pudo mostrar el apunte.
        </div>
      )}

      {confirmDeleteOpen && note ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 px-4 py-6">
          <div
            role="dialog"
            aria-modal="true"
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl"
          >
            <div className="flex items-start justify-between gap-4">
              <h2 className="text-lg font-semibold text-slate-900">Confirmar eliminación</h2>
              <button
                type="button"
                aria-label="Cerrar"
                onClick={() => {
                  if (!deleting) {
                    setConfirmDeleteOpen(false);
                  }
                }}
                className="rounded-lg p-1 text-slate-400 transition hover:bg-slate-100 hover:text-slate-600"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>
            <p className="mt-3 text-sm text-slate-600">
              ¿Seguro que deseas eliminar el apunte <strong>{note.titulo}</strong>?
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
                onClick={() => setConfirmDeleteOpen(false)}
                disabled={deleting}
                className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
              >
                Cancelar
              </button>
              <button
                type="button"
                data-testid="apunte-delete-confirm"
                onClick={handleDelete}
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
